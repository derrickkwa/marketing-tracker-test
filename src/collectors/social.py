"""Social media data collectors (Reddit, YouTube)"""

import time
from datetime import datetime, timedelta
from typing import Dict, List, Any
import praw
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from .base import BaseCollector


class RedditCollector(BaseCollector):
    """Collector for Reddit mentions and sentiment"""

    def __init__(self, config):
        super().__init__(config)
        self.reddit = None

    def is_configured(self) -> bool:
        """Check if Reddit is properly configured"""
        return (
            self.config.is_enabled('reddit') and
            self.config.reddit_client_id and
            self.config.reddit_client_secret
        )

    def _initialize_reddit(self):
        """Initialize Reddit API connection"""
        if self.reddit is None:
            try:
                self.reddit = praw.Reddit(
                    client_id=self.config.reddit_client_id,
                    client_secret=self.config.reddit_client_secret,
                    user_agent=self.config.reddit_user_agent
                )
                self.log("Reddit API initialized")
            except Exception as e:
                self.log(f"Failed to initialize Reddit API: {e}")
                raise

    def collect(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Collect Reddit data for the week"""
        if not self.is_configured():
            self.log("Reddit is not properly configured")
            return {}

        self._initialize_reddit()
        self.log("Collecting Reddit data...")

        subreddits = self.config.get_source_config('reddit').get('subreddits', [])
        all_keywords = (
            self.config.brand_keywords +
            self.config.category_keywords +
            self.config.problem_keywords +
            [comp['name'] for comp in self.config.competitors]
        )

        results = []

        for keyword in all_keywords:
            keyword_data = self._search_keyword(keyword, subreddits, week_start, week_end)
            if keyword_data:
                results.append(keyword_data)

        self.log(f"Collected Reddit data for {len(results)} keywords")

        return {'reddit_data': results}

    def _search_keyword(
        self,
        keyword: str,
        subreddits: List[str],
        week_start: datetime,
        week_end: datetime
    ) -> Dict[str, Any]:
        """Search for a keyword across subreddits"""
        try:
            all_posts = []
            mention_count = 0
            positive = 0
            neutral = 0
            negative = 0

            # Search across all subreddits
            for subreddit_name in subreddits:
                try:
                    subreddit = self.reddit.subreddit(subreddit_name)

                    # Search for keyword
                    for submission in subreddit.search(
                        keyword,
                        time_filter='week',
                        limit=100
                    ):
                        # Check if post is within our week
                        post_date = datetime.fromtimestamp(submission.created_utc)
                        if week_start <= post_date <= week_end:
                            mention_count += 1

                            # Basic sentiment analysis (simplified)
                            sentiment = self._analyze_sentiment(submission.title + " " + submission.selftext)

                            if sentiment == 'positive':
                                positive += 1
                            elif sentiment == 'negative':
                                negative += 1
                            else:
                                neutral += 1

                            # Store top posts
                            if submission.score > 10:  # Only save posts with some engagement
                                all_posts.append({
                                    'title': submission.title,
                                    'subreddit': subreddit_name,
                                    'score': submission.score,
                                    'num_comments': submission.num_comments,
                                    'url': f"https://reddit.com{submission.permalink}",
                                    'created': post_date.isoformat(),
                                    'sentiment': sentiment
                                })

                    time.sleep(0.5)  # Rate limiting

                except Exception as e:
                    self.log(f"Error searching r/{subreddit_name} for '{keyword}': {e}")
                    continue

            # Sort posts by score
            all_posts.sort(key=lambda x: x['score'], reverse=True)

            return {
                'platform': 'reddit',
                'keyword': keyword,
                'mention_count': mention_count,
                'positive_mentions': positive,
                'negative_mentions': negative,
                'neutral_mentions': neutral,
                'top_posts': all_posts[:10],  # Top 10 posts
                'platform_data': {
                    'subreddits_searched': subreddits
                }
            }

        except Exception as e:
            self.log(f"Error collecting Reddit data for '{keyword}': {e}")
            return None

    def _analyze_sentiment(self, text: str) -> str:
        """
        Basic sentiment analysis

        This is a simplified version. For production, consider using
        a proper sentiment analysis library like TextBlob or VADER.
        """
        text_lower = text.lower()

        # Positive indicators
        positive_words = [
            'love', 'great', 'amazing', 'excellent', 'perfect', 'best',
            'recommend', 'helped', 'worked', 'fantastic', 'wonderful'
        ]

        # Negative indicators
        negative_words = [
            'hate', 'terrible', 'awful', 'worst', 'useless', 'broken',
            'disappointed', 'waste', 'poor', 'bad', 'frustrated'
        ]

        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)

        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'


class YouTubeCollector(BaseCollector):
    """Collector for YouTube content and trends"""

    def __init__(self, config):
        super().__init__(config)
        self.youtube = None

    def is_configured(self) -> bool:
        """Check if YouTube is properly configured"""
        return (
            self.config.is_enabled('youtube') and
            self.config.youtube_api_key
        )

    def _initialize_youtube(self):
        """Initialize YouTube API connection"""
        if self.youtube is None:
            try:
                self.youtube = build('youtube', 'v3', developerKey=self.config.youtube_api_key)
                self.log("YouTube API initialized")
            except Exception as e:
                self.log(f"Failed to initialize YouTube API: {e}")
                raise

    def collect(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Collect YouTube data for the week"""
        if not self.is_configured():
            self.log("YouTube is not properly configured")
            return {}

        self._initialize_youtube()
        self.log("Collecting YouTube data...")

        # Keywords to search
        search_queries = (
            self.config.category_keywords +
            self.config.problem_keywords +
            [f"{comp['name']} review" for comp in self.config.competitors]
        )

        results = []

        for query in search_queries:
            query_data = self._search_videos(query, week_start, week_end)
            if query_data:
                results.append(query_data)

        self.log(f"Collected YouTube data for {len(results)} queries")

        return {'youtube_data': results}

    def _search_videos(
        self,
        query: str,
        week_start: datetime,
        week_end: datetime
    ) -> Dict[str, Any]:
        """Search for videos matching a query"""
        try:
            # Format dates for YouTube API
            published_after = week_start.isoformat() + 'Z'
            published_before = week_end.isoformat() + 'Z'

            # Search request
            request = self.youtube.search().list(
                part='snippet',
                q=query,
                type='video',
                publishedAfter=published_after,
                publishedBefore=published_before,
                maxResults=50,
                order='relevance'
            )

            response = request.execute()

            videos = []
            total_videos = response.get('pageInfo', {}).get('totalResults', 0)

            for item in response.get('items', []):
                video = {
                    'video_id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'channel': item['snippet']['channelTitle'],
                    'published_at': item['snippet']['publishedAt'],
                    'description': item['snippet']['description'][:200],  # Truncate
                    'url': f"https://www.youtube.com/watch?v={item['id']['videoId']}"
                }

                # Get video statistics
                stats = self._get_video_stats(item['id']['videoId'])
                if stats:
                    video.update(stats)

                videos.append(video)

            return {
                'platform': 'youtube',
                'keyword': query,
                'mention_count': total_videos,
                'top_posts': videos[:10],  # Top 10 videos
                'platform_data': {
                    'total_results': total_videos,
                    'videos_analyzed': len(videos)
                }
            }

        except HttpError as e:
            self.log(f"YouTube API error for query '{query}': {e}")
            return None
        except Exception as e:
            self.log(f"Error collecting YouTube data for '{query}': {e}")
            return None

    def _get_video_stats(self, video_id: str) -> Dict[str, Any]:
        """Get statistics for a specific video"""
        try:
            request = self.youtube.videos().list(
                part='statistics',
                id=video_id
            )

            response = request.execute()

            if response.get('items'):
                stats = response['items'][0]['statistics']
                return {
                    'view_count': int(stats.get('viewCount', 0)),
                    'like_count': int(stats.get('likeCount', 0)),
                    'comment_count': int(stats.get('commentCount', 0))
                }

        except Exception as e:
            self.log(f"Error getting stats for video {video_id}: {e}")

        return {}


class SocialCollector(BaseCollector):
    """Unified social media collector"""

    def __init__(self, config):
        super().__init__(config)
        self.reddit_collector = RedditCollector(config)
        self.youtube_collector = YouTubeCollector(config)

    def is_configured(self) -> bool:
        """Check if any social platform is configured"""
        return (
            self.reddit_collector.is_configured() or
            self.youtube_collector.is_configured()
        )

    def collect(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Collect data from all social platforms"""
        all_data = []

        # Collect Reddit data
        if self.reddit_collector.is_configured():
            reddit_data = self.reddit_collector.collect(week_start, week_end)
            if reddit_data and 'reddit_data' in reddit_data:
                all_data.extend(reddit_data['reddit_data'])

        # Collect YouTube data
        if self.youtube_collector.is_configured():
            youtube_data = self.youtube_collector.collect(week_start, week_end)
            if youtube_data and 'youtube_data' in youtube_data:
                all_data.extend(youtube_data['youtube_data'])

        return {'social_data': all_data}

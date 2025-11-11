"""Trends analyzer for social sentiment and market signals"""

from typing import Dict, List, Any
from collections import Counter


class SocialSentimentAnalyzer:
    """Analyzes social media sentiment and trending topics"""

    def __init__(self, config, database):
        self.config = config
        self.db = database

    def analyze(self, snapshot_id: int) -> Dict[str, Any]:
        """Analyze social sentiment data"""
        # Get social data
        with self.db.get_session() as session:
            from src.storage.models import SocialData

            social_data = session.query(SocialData).filter(
                SocialData.snapshot_id == snapshot_id
            ).all()

        if not social_data:
            return {'status': 'no_data', 'insights': []}

        # Analyze by platform
        reddit_analysis = self._analyze_platform(
            [s for s in social_data if s.platform == 'reddit']
        )
        youtube_analysis = self._analyze_platform(
            [s for s in social_data if s.platform == 'youtube']
        )

        # Extract trending topics
        trending_topics = self._extract_trending_topics(social_data)

        # Analyze sentiment
        sentiment_summary = self._analyze_sentiment(social_data)

        # Generate insights
        insights = self._generate_insights(
            reddit_analysis,
            youtube_analysis,
            trending_topics,
            sentiment_summary
        )

        return {
            'status': 'analyzed',
            'reddit': reddit_analysis,
            'youtube': youtube_analysis,
            'trending_topics': trending_topics,
            'sentiment': sentiment_summary,
            'insights': insights
        }

    def _analyze_platform(self, platform_data: List[Any]) -> Dict[str, Any]:
        """Analyze data from a specific platform"""
        if not platform_data:
            return {'total_mentions': 0, 'top_keywords': []}

        total_mentions = sum(d.mention_count for d in platform_data)

        # Find top keywords by mention count
        keyword_mentions = [(d.keyword, d.mention_count) for d in platform_data]
        keyword_mentions.sort(key=lambda x: x[1], reverse=True)

        # Get top posts
        all_top_posts = []
        for data in platform_data:
            if data.top_posts:
                all_top_posts.extend(data.top_posts[:3])  # Top 3 from each keyword

        # Sort by engagement (score for Reddit, views for YouTube)
        if all_top_posts:
            if 'score' in all_top_posts[0]:
                all_top_posts.sort(key=lambda x: x.get('score', 0), reverse=True)
            elif 'view_count' in all_top_posts[0]:
                all_top_posts.sort(key=lambda x: x.get('view_count', 0), reverse=True)

        return {
            'total_mentions': total_mentions,
            'top_keywords': keyword_mentions[:5],
            'top_content': all_top_posts[:5]
        }

    def _extract_trending_topics(self, social_data: List[Any]) -> List[Dict[str, Any]]:
        """Extract trending topics from social data"""
        topics = []

        for data in social_data:
            if data.trending_topics:
                topics.extend(data.trending_topics)

        # Count topic frequency
        topic_counter = Counter(topics)

        return [
            {'topic': topic, 'frequency': count}
            for topic, count in topic_counter.most_common(10)
        ]

    def _analyze_sentiment(self, social_data: List[Any]) -> Dict[str, Any]:
        """Analyze overall sentiment"""
        total_positive = sum(d.positive_mentions for d in social_data)
        total_negative = sum(d.negative_mentions for d in social_data)
        total_neutral = sum(d.neutral_mentions for d in social_data)

        total = total_positive + total_negative + total_neutral

        if total == 0:
            return {'status': 'no_sentiment_data'}

        return {
            'positive_percentage': (total_positive / total) * 100,
            'negative_percentage': (total_negative / total) * 100,
            'neutral_percentage': (total_neutral / total) * 100,
            'total_analyzed': total,
            'overall_sentiment': self._determine_overall_sentiment(
                total_positive,
                total_negative,
                total_neutral
            )
        }

    def _determine_overall_sentiment(
        self,
        positive: int,
        negative: int,
        neutral: int
    ) -> str:
        """Determine overall sentiment direction"""
        if positive > negative * 1.5:
            return 'positive'
        elif negative > positive * 1.5:
            return 'negative'
        else:
            return 'mixed'

    def _generate_insights(
        self,
        reddit_analysis: Dict[str, Any],
        youtube_analysis: Dict[str, Any],
        trending_topics: List[Dict[str, Any]],
        sentiment_summary: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate insights from social analysis"""
        insights = []

        # Reddit volume insights
        if reddit_analysis['total_mentions'] > 100:
            insights.append({
                'category': 'social_sentiment',
                'priority': 'medium',
                'title': 'High Reddit discussion volume',
                'description': f"Found {reddit_analysis['total_mentions']} Reddit mentions this week. Active community discussion.",
                'is_actionable': True,
                'suggested_actions': [
                    'Monitor Reddit discussions for customer pain points',
                    'Consider engaging with the community (if appropriate)',
                    'Extract messaging insights from discussions'
                ]
            })

        # YouTube content insights
        if youtube_analysis['total_mentions'] > 20:
            insights.append({
                'category': 'social_sentiment',
                'priority': 'low',
                'title': 'Active YouTube content creation',
                'description': f"Found {youtube_analysis['total_mentions']} relevant YouTube videos this week.",
                'is_actionable': True,
                'suggested_actions': [
                    'Review top videos for messaging insights',
                    'Consider YouTube influencer partnerships',
                    'Identify content gaps to fill'
                ]
            })

        # Sentiment insights
        if sentiment_summary.get('status') != 'no_sentiment_data':
            overall = sentiment_summary['overall_sentiment']

            if overall == 'negative':
                insights.append({
                    'category': 'social_sentiment',
                    'priority': 'high',
                    'title': 'Negative sentiment detected',
                    'description': f"{sentiment_summary['negative_percentage']:.1f}% of mentions show negative sentiment. Investigate customer concerns.",
                    'is_actionable': True,
                    'suggested_actions': [
                        'Review negative posts for common complaints',
                        'Address product or service issues',
                        'Consider reputation management'
                    ]
                })
            elif overall == 'positive':
                insights.append({
                    'category': 'social_sentiment',
                    'priority': 'low',
                    'title': 'Positive sentiment',
                    'description': f"{sentiment_summary['positive_percentage']:.1f}% of mentions show positive sentiment.",
                    'is_actionable': True,
                    'suggested_actions': [
                        'Collect testimonials from positive mentions',
                        'Amplify positive content in marketing'
                    ]
                })

        # Trending topics
        if trending_topics:
            top_topic = trending_topics[0]
            insights.append({
                'category': 'social_sentiment',
                'priority': 'medium',
                'title': f"Trending topic: {top_topic['topic']}",
                'description': f"'{top_topic['topic']}' appeared {top_topic['frequency']} times in discussions.",
                'is_actionable': True,
                'suggested_actions': [
                    f"Create content addressing '{top_topic['topic']}'",
                    'Incorporate into ad messaging'
                ]
            })

        return insights


class MarketSignalsAnalyzer:
    """Analyzes market micro-signals and category shifts"""

    def __init__(self, config, database):
        self.config = config
        self.db = database
        self.significance_threshold = config.significance_threshold

    def analyze(self, snapshot_id: int) -> Dict[str, Any]:
        """Analyze market signals"""
        # Get market signals
        with self.db.get_session() as session:
            from src.storage.models import MarketSignal

            signals = session.query(MarketSignal).filter(
                MarketSignal.snapshot_id == snapshot_id
            ).all()

        if not signals:
            return {'status': 'no_data', 'insights': []}

        # Group by signal type
        ideology_signals = [s for s in signals if s.signal_type == 'training_ideology']
        behavior_signals = [s for s in signals if s.signal_type == 'behavior']
        category_signals = [s for s in signals if s.signal_type == 'product_category']

        # Find significant changes
        significant_changes = self._find_significant_changes(signals)

        # Generate insights
        insights = self._generate_insights(
            ideology_signals,
            behavior_signals,
            category_signals,
            significant_changes
        )

        return {
            'status': 'analyzed',
            'ideology_signals': self._summarize_signals(ideology_signals),
            'behavior_signals': self._summarize_signals(behavior_signals),
            'category_signals': self._summarize_signals(category_signals),
            'significant_changes': significant_changes,
            'insights': insights
        }

    def _summarize_signals(self, signals: List[Any]) -> List[Dict[str, Any]]:
        """Summarize a list of signals"""
        return [
            {
                'name': s.signal_name,
                'interest_score': s.interest_score,
                'change': s.week_over_week_change,
                'trend': s.trend_direction
            }
            for s in signals
        ]

    def _find_significant_changes(self, signals: List[Any]) -> List[Dict[str, Any]]:
        """Find signals with significant changes"""
        significant = []

        for signal in signals:
            if (signal.week_over_week_change is not None and
                abs(signal.week_over_week_change) >= self.significance_threshold):
                significant.append({
                    'type': signal.signal_type,
                    'name': signal.signal_name,
                    'change': signal.week_over_week_change,
                    'direction': signal.trend_direction,
                    'interest_score': signal.interest_score
                })

        # Sort by absolute change
        significant.sort(key=lambda x: abs(x['change']), reverse=True)

        return significant

    def _generate_insights(
        self,
        ideology_signals: List[Any],
        behavior_signals: List[Any],
        category_signals: List[Any],
        significant_changes: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate insights from market signals"""
        insights = []

        # Significant change insights
        for change in significant_changes[:3]:  # Top 3 changes
            direction = 'rising' if change['change'] > 0 else 'falling'

            insights.append({
                'category': 'market_signals',
                'priority': 'high' if abs(change['change']) > 20 else 'medium',
                'title': f"{change['name']} is {direction}",
                'description': f"Interest in '{change['name']}' changed {change['change']:.1f}% this week. This signals a shift in {change['type'].replace('_', ' ')}.",
                'is_actionable': True,
                'suggested_actions': self._generate_signal_actions(change)
            })

        return insights

    def _generate_signal_actions(self, change: Dict[str, Any]) -> List[str]:
        """Generate action items based on signal type"""
        if change['direction'] == 'rising':
            if change['type'] == 'behavior':
                return [
                    f"Create content addressing '{change['name']}'",
                    f"Test ad messaging around '{change['name']}'",
                    'Position product as solution to this problem'
                ]
            elif change['type'] == 'training_ideology':
                return [
                    f"Align messaging with '{change['name']}'",
                    'Adjust content strategy',
                    'Review product positioning'
                ]
            else:
                return [
                    f"Monitor '{change['name']}' trend",
                    'Consider product category expansion'
                ]
        else:  # falling
            return [
                f"Reduce emphasis on '{change['name']}'",
                'Reallocate budget to rising trends'
            ]

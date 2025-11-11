"""Google Trends data collector"""

import time
from datetime import datetime, timedelta
from typing import Dict, List, Any
from pytrends.request import TrendReq
import pandas as pd

from .base import BaseCollector


class GoogleTrendsCollector(BaseCollector):
    """Collector for Google Trends data"""

    def __init__(self, config):
        super().__init__(config)
        self.pytrends = None

    def is_configured(self) -> bool:
        """Check if Google Trends is enabled"""
        return self.config.is_enabled('google_trends')

    def _initialize_pytrends(self):
        """Initialize pytrends connection"""
        if self.pytrends is None:
            self.pytrends = TrendReq(
                hl='en-US',
                tz=360,
                retries=3,
                backoff_factor=0.5
            )

    def collect(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Collect Google Trends data for the week"""
        if not self.is_configured():
            self.log("Google Trends is not enabled")
            return {}

        self._initialize_pytrends()
        self.log("Collecting Google Trends data...")

        # Collect data for different keyword categories
        all_trends = []

        # Category keywords
        category_trends = self._collect_keyword_batch(
            self.config.category_keywords,
            'category',
            week_start,
            week_end
        )
        all_trends.extend(category_trends)

        # Brand keywords
        brand_trends = self._collect_keyword_batch(
            self.config.brand_keywords,
            'brand',
            week_start,
            week_end
        )
        all_trends.extend(brand_trends)

        # Competitor keywords
        competitor_keywords = []
        for comp in self.config.competitors:
            competitor_keywords.extend([comp['name']] + comp.get('aliases', []))

        competitor_trends = self._collect_keyword_batch(
            competitor_keywords,
            'competitor',
            week_start,
            week_end
        )
        all_trends.extend(competitor_trends)

        # Problem keywords
        problem_trends = self._collect_keyword_batch(
            self.config.problem_keywords,
            'problem',
            week_start,
            week_end
        )
        all_trends.extend(problem_trends)

        # Solution keywords
        solution_trends = self._collect_keyword_batch(
            self.config.solution_keywords,
            'solution',
            week_start,
            week_end
        )
        all_trends.extend(solution_trends)

        # Calculate Share of Search for brand and competitors
        sos_data = self._calculate_share_of_search(all_trends)

        self.log(f"Collected trends for {len(all_trends)} keywords")

        return {
            'trends': all_trends,
            'share_of_search': sos_data
        }

    def _collect_keyword_batch(
        self,
        keywords: List[str],
        category: str,
        week_start: datetime,
        week_end: datetime,
        batch_size: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Collect trends for a batch of keywords

        Google Trends API limits to 5 keywords per request
        """
        results = []

        if not keywords:
            return results

        # Process in batches
        for i in range(0, len(keywords), batch_size):
            batch = keywords[i:i + batch_size]

            try:
                # Build payload
                self.pytrends.build_payload(
                    batch,
                    cat=0,
                    timeframe=self._get_timeframe(week_start, week_end),
                    geo='US',
                    gprop=''
                )

                # Get interest over time
                interest_df = self.pytrends.interest_over_time()

                if not interest_df.empty:
                    # Get the most recent week's data
                    for keyword in batch:
                        if keyword in interest_df.columns:
                            # Get latest value
                            latest_value = interest_df[keyword].iloc[-1] if len(interest_df) > 0 else 0

                            # Calculate average for the week
                            week_avg = interest_df[keyword].mean()

                            results.append({
                                'keyword': keyword,
                                'category': category,
                                'interest_score': float(latest_value),
                                'week_average': float(week_avg),
                                'raw_data': interest_df[keyword].to_dict()
                            })

                # Rate limiting - be nice to Google
                time.sleep(2)

            except Exception as e:
                self.log(f"Error collecting trends for batch {batch}: {e}")

        return results

    def _get_timeframe(self, week_start: datetime, week_end: datetime) -> str:
        """
        Get timeframe string for pytrends

        Format: 'YYYY-MM-DD YYYY-MM-DD'
        """
        start_str = week_start.strftime('%Y-%m-%d')
        end_str = week_end.strftime('%Y-%m-%d')
        return f'{start_str} {end_str}'

    def _calculate_share_of_search(self, trends_data: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate Share of Search for brand vs competitors

        Share of Search = (Brand searches / Total category searches) * 100
        """
        # Get brand and competitor interest scores
        brand_score = 0
        competitor_scores = {}
        total_score = 0

        for trend in trends_data:
            if trend['category'] == 'brand':
                brand_score += trend['interest_score']
                total_score += trend['interest_score']
            elif trend['category'] == 'competitor':
                comp_name = trend['keyword']
                if comp_name not in competitor_scores:
                    competitor_scores[comp_name] = 0
                competitor_scores[comp_name] += trend['interest_score']
                total_score += trend['interest_score']

        # Calculate percentages
        sos = {}

        if total_score > 0:
            sos['brand'] = (brand_score / total_score) * 100

            for comp_name, score in competitor_scores.items():
                sos[comp_name] = (score / total_score) * 100

        return sos

    def get_historical_comparison(
        self,
        keyword: str,
        current_week: datetime,
        num_weeks: int = 4
    ) -> Dict[str, Any]:
        """
        Get historical trend comparison for a keyword

        Args:
            keyword: The keyword to analyze
            current_week: The current week start date
            num_weeks: Number of weeks to look back

        Returns:
            Dictionary with historical comparison data
        """
        try:
            # Calculate date range
            end_date = current_week
            start_date = current_week - timedelta(weeks=num_weeks)

            # Build payload
            self.pytrends.build_payload(
                [keyword],
                cat=0,
                timeframe=self._get_timeframe(start_date, end_date),
                geo='US',
                gprop=''
            )

            # Get interest over time
            interest_df = self.pytrends.interest_over_time()

            if not interest_df.empty and keyword in interest_df.columns:
                values = interest_df[keyword].tolist()

                # Calculate metrics
                current_value = values[-1] if values else 0
                previous_value = values[-2] if len(values) > 1 else 0
                avg_value = sum(values) / len(values) if values else 0

                week_over_week_change = self.calculate_percentage_change(
                    current_value,
                    previous_value
                )

                return {
                    'current_value': current_value,
                    'previous_value': previous_value,
                    'average': avg_value,
                    'week_over_week_change': week_over_week_change,
                    'trend_direction': self.determine_trend_direction(week_over_week_change),
                    'historical_values': values
                }

        except Exception as e:
            self.log(f"Error getting historical comparison for {keyword}: {e}")

        return {}

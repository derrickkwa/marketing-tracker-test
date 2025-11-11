"""Competitor and ad tracking collector"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any
from pathlib import Path

from .base import BaseCollector


class CompetitorAdCollector(BaseCollector):
    """
    Collector for competitor ad tracking

    Note: Meta Ad Library doesn't have a straightforward public API.
    This collector supports manual data input through JSON files.

    To use:
    1. Visit Meta Ad Library (https://www.facebook.com/ads/library/)
    2. Search for competitor brands
    3. Export or manually record ad data
    4. Save to data/ads/YYYY-MM-DD.json
    """

    def __init__(self, config):
        super().__init__(config)
        self.ads_data_dir = os.path.join(
            Path(config.database_path).parent,
            'ads'
        )
        os.makedirs(self.ads_data_dir, exist_ok=True)

    def is_configured(self) -> bool:
        """Check if ad tracking is enabled"""
        return self.config.is_enabled('meta_ad_library')

    def collect(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """
        Collect competitor ad data

        Looks for manually created JSON files in data/ads/ directory
        """
        if not self.is_configured():
            self.log("Meta Ad Library tracking is not enabled")
            return {}

        self.log("Collecting competitor ad data...")

        # Look for data file for this week
        week_str = week_start.strftime('%Y-%m-%d')
        data_file = os.path.join(self.ads_data_dir, f'{week_str}.json')

        if os.path.exists(data_file):
            with open(data_file, 'r') as f:
                manual_data = json.load(f)
                self.log(f"Loaded manual ad data from {data_file}")
                return self._process_manual_data(manual_data)
        else:
            self.log(f"No ad data file found for week {week_str}")
            self.log(f"To add ad data, create: {data_file}")
            return self._generate_template_data()

    def _process_manual_data(self, manual_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process manually entered ad data"""
        competitor_data = []

        for competitor in self.config.competitors:
            comp_name = competitor['name']

            if comp_name in manual_data:
                comp_ads = manual_data[comp_name]

                competitor_data.append({
                    'competitor_name': comp_name,
                    'active_ads_count': comp_ads.get('active_ads_count', 0),
                    'new_ads_count': comp_ads.get('new_ads_count', 0),
                    'ad_themes': comp_ads.get('ad_themes', []),
                    'detected_prices': comp_ads.get('prices', []),
                    'has_promotion': comp_ads.get('has_promotion', False),
                    'promotion_details': comp_ads.get('promotion_details', ''),
                    'notable_changes': comp_ads.get('notable_changes', [])
                })

        return {'competitor_data': competitor_data}

    def _generate_template_data(self) -> Dict[str, Any]:
        """Generate empty template for competitors"""
        competitor_data = []

        for competitor in self.config.competitors:
            competitor_data.append({
                'competitor_name': competitor['name'],
                'active_ads_count': 0,
                'new_ads_count': 0,
                'ad_themes': [],
                'detected_prices': [],
                'has_promotion': False,
                'promotion_details': '',
                'notable_changes': []
            })

        return {'competitor_data': competitor_data}

    def create_template_file(self, week_start: datetime) -> str:
        """Create a template JSON file for manual data entry"""
        week_str = week_start.strftime('%Y-%m-%d')
        template_file = os.path.join(self.ads_data_dir, f'{week_str}_template.json')

        template = {}
        for competitor in self.config.competitors:
            template[competitor['name']] = {
                'active_ads_count': 0,
                'new_ads_count': 0,
                'ad_themes': [
                    # Examples: "emotional", "feature-led", "UGC", "educational", "testimonial"
                ],
                'prices': [
                    # Examples: 29.99, 34.99
                ],
                'has_promotion': False,
                'promotion_details': '',
                'notable_changes': [
                    # Examples: "New video ad format", "Influencer partnership", "Price drop"
                ]
            }

        with open(template_file, 'w') as f:
            json.dump(template, f, indent=2)

        self.log(f"Created template file: {template_file}")
        return template_file


class MarketSignalsCollector(BaseCollector):
    """
    Collector for product and category micro-signals (Pillar 4)

    Tracks:
    - Training ideology trends
    - Behavior/problem trends
    - Product category shifts
    """

    def __init__(self, config):
        super().__init__(config)

    def is_configured(self) -> bool:
        """Always enabled as it uses Google Trends data"""
        return True

    def collect(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """Collect market micro-signals"""
        from .trends import GoogleTrendsCollector

        self.log("Collecting market micro-signals...")

        trends_collector = GoogleTrendsCollector(self.config)

        if not trends_collector.is_configured():
            self.log("Google Trends not configured, skipping market signals")
            return {}

        signals = []

        # Training ideology signals
        ideology_signals = self._collect_ideology_signals(
            trends_collector,
            week_start,
            week_end
        )
        signals.extend(ideology_signals)

        # Behavior/problem signals
        behavior_signals = self._collect_behavior_signals(
            trends_collector,
            week_start,
            week_end
        )
        signals.extend(behavior_signals)

        # Product category signals
        category_signals = self._collect_category_signals(
            trends_collector,
            week_start,
            week_end
        )
        signals.extend(category_signals)

        self.log(f"Collected {len(signals)} market signals")

        return {'market_signals': signals}

    def _collect_ideology_signals(
        self,
        trends_collector,
        week_start: datetime,
        week_end: datetime
    ) -> List[Dict[str, Any]]:
        """Collect training ideology trend signals"""
        signals = []

        keywords = self.config.training_ideology_keywords

        for keyword in keywords:
            comparison = trends_collector.get_historical_comparison(
                keyword,
                week_start,
                num_weeks=4
            )

            if comparison:
                signals.append({
                    'signal_type': 'training_ideology',
                    'signal_name': keyword,
                    'interest_score': comparison.get('current_value', 0),
                    'week_over_week_change': comparison.get('week_over_week_change', 0),
                    'trend_direction': comparison.get('trend_direction', 'stable'),
                    'related_keywords': [],
                    'context_data': {
                        'historical_values': comparison.get('historical_values', []),
                        'average': comparison.get('average', 0)
                    }
                })

        return signals

    def _collect_behavior_signals(
        self,
        trends_collector,
        week_start: datetime,
        week_end: datetime
    ) -> List[Dict[str, Any]]:
        """Collect behavior/problem trend signals"""
        signals = []

        keywords = self.config.problem_keywords

        for keyword in keywords:
            comparison = trends_collector.get_historical_comparison(
                keyword,
                week_start,
                num_weeks=4
            )

            if comparison:
                signals.append({
                    'signal_type': 'behavior',
                    'signal_name': keyword,
                    'interest_score': comparison.get('current_value', 0),
                    'week_over_week_change': comparison.get('week_over_week_change', 0),
                    'trend_direction': comparison.get('trend_direction', 'stable'),
                    'related_keywords': [],
                    'context_data': {
                        'historical_values': comparison.get('historical_values', []),
                        'average': comparison.get('average', 0)
                    }
                })

        return signals

    def _collect_category_signals(
        self,
        trends_collector,
        week_start: datetime,
        week_end: datetime
    ) -> List[Dict[str, Any]]:
        """Collect product category trend signals"""
        signals = []

        keywords = self.config.category_keywords

        for keyword in keywords:
            comparison = trends_collector.get_historical_comparison(
                keyword,
                week_start,
                num_weeks=4
            )

            if comparison:
                signals.append({
                    'signal_type': 'product_category',
                    'signal_name': keyword,
                    'interest_score': comparison.get('current_value', 0),
                    'week_over_week_change': comparison.get('week_over_week_change', 0),
                    'trend_direction': comparison.get('trend_direction', 'stable'),
                    'related_keywords': [],
                    'context_data': {
                        'historical_values': comparison.get('historical_values', []),
                        'average': comparison.get('average', 0)
                    }
                })

        return signals

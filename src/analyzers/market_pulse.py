"""Market pulse analyzer - analyzes overall market trends"""

from typing import Dict, List, Any, Optional
from datetime import datetime


class MarketPulseAnalyzer:
    """Analyzes overall market demand and category trends"""

    def __init__(self, config, database):
        self.config = config
        self.db = database
        self.significance_threshold = config.significance_threshold

    def analyze(self, current_snapshot_id: int) -> Dict[str, Any]:
        """
        Analyze market pulse for the current snapshot

        Returns insights about:
        - Category demand changes
        - Top rising/falling keywords
        - Overall market direction
        """
        # Get current and historical trends
        trends = self.db.get_trends_for_snapshot(current_snapshot_id)

        # Get recent snapshots for comparison
        recent_snapshots = self.db.get_recent_snapshots(
            self.config.lookback_weeks + 1
        )

        if len(recent_snapshots) < 2:
            return self._generate_first_week_analysis(trends)

        # Analyze category demand
        category_analysis = self._analyze_category_demand(trends)

        # Find rising and falling keywords
        rising_keywords = self._find_rising_keywords(trends)
        falling_keywords = self._find_falling_keywords(trends)

        # Determine overall market direction
        market_direction = self._determine_market_direction(trends)

        # Generate insights
        insights = self._generate_insights(
            category_analysis,
            rising_keywords,
            falling_keywords,
            market_direction
        )

        return {
            'category_demand': category_analysis,
            'rising_keywords': rising_keywords,
            'falling_keywords': falling_keywords,
            'market_direction': market_direction,
            'insights': insights
        }

    def _analyze_category_demand(self, trends: List[Any]) -> Dict[str, Any]:
        """Analyze overall category demand trends"""
        category_trends = [t for t in trends if t.category == 'category']

        if not category_trends:
            return {'status': 'no_data'}

        # Calculate average interest
        avg_interest = sum(t.interest_score for t in category_trends) / len(category_trends)

        # Calculate average change
        changes = [t.week_over_week_change for t in category_trends if t.week_over_week_change is not None]
        avg_change = sum(changes) / len(changes) if changes else 0

        # Determine status
        if avg_change >= self.significance_threshold:
            status = 'expanding'
        elif avg_change <= -self.significance_threshold:
            status = 'declining'
        else:
            status = 'stable'

        return {
            'status': status,
            'average_interest': avg_interest,
            'average_change': avg_change,
            'num_keywords_tracked': len(category_trends)
        }

    def _find_rising_keywords(self, trends: List[Any], limit: int = 5) -> List[Dict[str, Any]]:
        """Find keywords with significant positive changes"""
        rising = []

        for trend in trends:
            if (trend.week_over_week_change is not None and
                trend.week_over_week_change >= self.significance_threshold):
                rising.append({
                    'keyword': trend.keyword,
                    'category': trend.category,
                    'change': trend.week_over_week_change,
                    'current_interest': trend.interest_score
                })

        # Sort by change percentage
        rising.sort(key=lambda x: x['change'], reverse=True)

        return rising[:limit]

    def _find_falling_keywords(self, trends: List[Any], limit: int = 5) -> List[Dict[str, Any]]:
        """Find keywords with significant negative changes"""
        falling = []

        for trend in trends:
            if (trend.week_over_week_change is not None and
                trend.week_over_week_change <= -self.significance_threshold):
                falling.append({
                    'keyword': trend.keyword,
                    'category': trend.category,
                    'change': trend.week_over_week_change,
                    'current_interest': trend.interest_score
                })

        # Sort by change percentage
        falling.sort(key=lambda x: x['change'])

        return falling[:limit]

    def _determine_market_direction(self, trends: List[Any]) -> str:
        """Determine overall market direction"""
        if not trends:
            return 'unknown'

        # Look at category and problem keywords
        relevant_trends = [
            t for t in trends
            if t.category in ['category', 'problem'] and t.week_over_week_change is not None
        ]

        if not relevant_trends:
            return 'unknown'

        avg_change = sum(t.week_over_week_change for t in relevant_trends) / len(relevant_trends)

        if avg_change >= self.significance_threshold:
            return 'rising'
        elif avg_change <= -self.significance_threshold:
            return 'falling'
        else:
            return 'stable'

    def _generate_insights(
        self,
        category_analysis: Dict[str, Any],
        rising_keywords: List[Dict[str, Any]],
        falling_keywords: List[Dict[str, Any]],
        market_direction: str
    ) -> List[Dict[str, Any]]:
        """Generate actionable insights from the analysis"""
        insights = []

        # Insight about overall market
        if market_direction == 'rising':
            insights.append({
                'category': 'market_pulse',
                'priority': 'high',
                'title': 'Market demand is expanding',
                'description': f"Overall category interest is up {category_analysis.get('average_change', 0):.1f}%. This is a good time to increase ad spend and capture growing demand.",
                'is_actionable': True,
                'suggested_actions': [
                    'Consider increasing ad budget',
                    'Expand keyword targeting',
                    'Launch new creative variants'
                ]
            })
        elif market_direction == 'falling':
            insights.append({
                'category': 'market_pulse',
                'priority': 'medium',
                'title': 'Market demand is declining',
                'description': f"Overall category interest is down {category_analysis.get('average_change', 0):.1f}%. Focus on efficiency and high-converting channels.",
                'is_actionable': True,
                'suggested_actions': [
                    'Optimize for conversion over volume',
                    'Focus on retargeting',
                    'Test promotional offers'
                ]
            })

        # Insights about rising keywords
        if rising_keywords:
            top_rising = rising_keywords[0]
            insights.append({
                'category': 'market_pulse',
                'priority': 'high',
                'title': f"'{top_rising['keyword']}' is trending up",
                'description': f"Search interest for '{top_rising['keyword']}' increased {top_rising['change']:.1f}% this week. Consider creating content or ads around this trend.",
                'is_actionable': True,
                'suggested_actions': [
                    f"Create ad copy mentioning '{top_rising['keyword']}'",
                    f"Add '{top_rising['keyword']}' to keyword targeting",
                    'Monitor this trend for continued growth'
                ]
            })

        # Insights about falling keywords
        if falling_keywords:
            top_falling = falling_keywords[0]
            insights.append({
                'category': 'market_pulse',
                'priority': 'low',
                'title': f"'{top_falling['keyword']}' is trending down",
                'description': f"Search interest for '{top_falling['keyword']}' decreased {top_falling['change']:.1f}% this week.",
                'is_actionable': True,
                'suggested_actions': [
                    f"Reduce spend on '{top_falling['keyword']}'",
                    'Monitor for further decline'
                ]
            })

        return insights

    def _generate_first_week_analysis(self, trends: List[Any]) -> Dict[str, Any]:
        """Generate analysis for the first week (no historical data)"""
        return {
            'category_demand': {
                'status': 'baseline',
                'message': 'First week - establishing baseline'
            },
            'rising_keywords': [],
            'falling_keywords': [],
            'market_direction': 'baseline',
            'insights': [{
                'category': 'market_pulse',
                'priority': 'low',
                'title': 'Baseline week established',
                'description': 'This is your first week of tracking. Continue running weekly to build historical comparison data.',
                'is_actionable': False,
                'suggested_actions': []
            }]
        }

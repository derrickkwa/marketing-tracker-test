"""Competition analyzer - analyzes competitor activity and Share of Search"""

from typing import Dict, List, Any, Optional
from datetime import datetime


class CompetitionAnalyzer:
    """Analyzes competitive landscape and Share of Search"""

    def __init__(self, config, database):
        self.config = config
        self.db = database
        self.significance_threshold = config.significance_threshold

    def analyze(self, current_snapshot_id: int, trends_data: List[Any]) -> Dict[str, Any]:
        """
        Analyze competitive landscape

        Returns insights about:
        - Share of Search changes
        - Competitor activity
        - Competitive intensity
        """
        # Calculate Share of Search
        sos_analysis = self._analyze_share_of_search(trends_data)

        # Analyze competitor activity (from social mentions)
        competitor_activity = self._analyze_competitor_activity(current_snapshot_id)

        # Generate insights
        insights = self._generate_insights(sos_analysis, competitor_activity)

        return {
            'share_of_search': sos_analysis,
            'competitor_activity': competitor_activity,
            'insights': insights
        }

    def _analyze_share_of_search(self, trends_data: List[Any]) -> Dict[str, Any]:
        """Calculate and analyze Share of Search"""
        # Get brand trends
        brand_trends = [t for t in trends_data if t.category == 'brand']
        brand_interest = sum(t.interest_score for t in brand_trends) if brand_trends else 0

        # Get competitor trends
        competitor_trends = [t for t in trends_data if t.category == 'competitor']

        # Group by competitor
        competitor_interest = {}
        for trend in competitor_trends:
            # Find which competitor this keyword belongs to
            comp_name = self._match_competitor(trend.keyword)
            if comp_name:
                if comp_name not in competitor_interest:
                    competitor_interest[comp_name] = 0
                competitor_interest[comp_name] += trend.interest_score

        # Calculate total
        total_interest = brand_interest + sum(competitor_interest.values())

        if total_interest == 0:
            return {'status': 'no_data', 'brand_sos': 0, 'competitors': {}}

        # Calculate percentages
        brand_sos = (brand_interest / total_interest) * 100
        competitor_sos = {
            comp: (interest / total_interest) * 100
            for comp, interest in competitor_interest.items()
        }

        # Sort competitors by SoS
        sorted_competitors = sorted(
            competitor_sos.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return {
            'status': 'calculated',
            'brand_sos': brand_sos,
            'competitors': dict(sorted_competitors),
            'total_interest': total_interest
        }

    def _match_competitor(self, keyword: str) -> Optional[str]:
        """Match a keyword to a competitor"""
        keyword_lower = keyword.lower()

        for comp in self.config.competitors:
            # Check main name
            if comp['name'].lower() == keyword_lower:
                return comp['name']

            # Check aliases
            for alias in comp.get('aliases', []):
                if alias.lower() == keyword_lower:
                    return comp['name']

        return None

    def _analyze_competitor_activity(self, snapshot_id: int) -> List[Dict[str, Any]]:
        """Analyze competitor activity from various sources"""
        activity = []

        # Get competitor data from database
        with self.db.get_session() as session:
            from src.storage.models import CompetitorData, SocialData

            # Get competitor ad data
            comp_data = session.query(CompetitorData).filter(
                CompetitorData.snapshot_id == snapshot_id
            ).all()

            for comp in comp_data:
                activity_info = {
                    'competitor': comp.competitor_name,
                    'active_ads': comp.active_ads_count,
                    'new_ads': comp.new_ads_count,
                    'has_promotion': comp.has_promotion,
                    'notable_changes': comp.notable_changes or []
                }

                # Get social mentions for this competitor
                social_mentions = session.query(SocialData).filter(
                    SocialData.snapshot_id == snapshot_id,
                    SocialData.keyword.ilike(f'%{comp.competitor_name}%')
                ).all()

                activity_info['social_mentions'] = sum(s.mention_count for s in social_mentions)

                activity.append(activity_info)

        return activity

    def _generate_insights(
        self,
        sos_analysis: Dict[str, Any],
        competitor_activity: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate competitive insights"""
        insights = []

        # Share of Search insights
        if sos_analysis['status'] == 'calculated':
            brand_sos = sos_analysis['brand_sos']
            competitors = sos_analysis['competitors']

            if brand_sos < 15:
                insights.append({
                    'category': 'competition',
                    'priority': 'high',
                    'title': 'Low Share of Search',
                    'description': f"Your Share of Search is {brand_sos:.1f}%. You're being outpaced by competitors in search demand.",
                    'is_actionable': True,
                    'suggested_actions': [
                        'Increase brand awareness campaigns',
                        'Expand SEO and content marketing',
                        'Consider brand-building initiatives'
                    ]
                })
            elif brand_sos > 30:
                insights.append({
                    'category': 'competition',
                    'priority': 'low',
                    'title': 'Strong Share of Search',
                    'description': f"Your Share of Search is {brand_sos:.1f}%. You're leading in search demand.",
                    'is_actionable': False,
                    'suggested_actions': [
                        'Maintain current brand presence',
                        'Monitor competitors for changes'
                    ]
                })

            # Top competitor insight
            if competitors:
                top_competitor = list(competitors.items())[0]
                if top_competitor[1] > brand_sos:
                    insights.append({
                        'category': 'competition',
                        'priority': 'medium',
                        'title': f"{top_competitor[0]} leads in search interest",
                        'description': f"{top_competitor[0]} has {top_competitor[1]:.1f}% Share of Search, ahead of your {brand_sos:.1f}%.",
                        'is_actionable': True,
                        'suggested_actions': [
                            f'Analyze {top_competitor[0]} marketing strategy',
                            'Identify gaps in your messaging',
                            'Consider competitive positioning ads'
                        ]
                    })

        # Competitor activity insights
        active_competitors = [c for c in competitor_activity if c['new_ads'] > 0]
        if active_competitors:
            for comp in active_competitors[:2]:  # Top 2
                insights.append({
                    'category': 'competition',
                    'priority': 'medium',
                    'title': f"{comp['competitor']} launched new ads",
                    'description': f"{comp['competitor']} launched {comp['new_ads']} new ads this week.",
                    'is_actionable': True,
                    'suggested_actions': [
                        f"Review {comp['competitor']}'s new ads in Meta Ad Library",
                        'Analyze their messaging and creative approach',
                        'Consider counter-positioning'
                    ]
                })

        # Promotional activity
        competitors_with_promos = [c for c in competitor_activity if c['has_promotion']]
        if competitors_with_promos:
            insights.append({
                'category': 'competition',
                'priority': 'high',
                'title': 'Competitors running promotions',
                'description': f"{len(competitors_with_promos)} competitor(s) are running promotions this week.",
                'is_actionable': True,
                'suggested_actions': [
                    'Consider launching a competitive promotion',
                    'Emphasize value proposition over price',
                    'Monitor impact on conversion rates'
                ]
            })

        return insights

"""Report generator for weekly market tracker"""

import os
from datetime import datetime
from typing import Dict, List, Any
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pathlib import Path


class ReportGenerator:
    """Generates weekly market reports"""

    def __init__(self, config, database):
        self.config = config
        self.db = database

        # Setup Jinja2 environment
        template_dir = os.path.join(
            Path(__file__).parent,
            'templates'
        )
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )

        # Custom filters
        self.env.filters['format_percentage'] = self._format_percentage
        self.env.filters['format_number'] = self._format_number
        self.env.filters['trend_emoji'] = self._trend_emoji
        self.env.filters['priority_badge'] = self._priority_badge

    def generate_report(
        self,
        snapshot_id: int,
        analysis_results: Dict[str, Any],
        format: str = 'markdown'
    ) -> str:
        """
        Generate weekly report

        Args:
            snapshot_id: Database snapshot ID
            analysis_results: Results from all analyzers
            format: 'markdown' or 'html'

        Returns:
            Path to generated report file
        """
        # Get snapshot
        with self.db.get_session() as session:
            from src.storage.models import WeeklySnapshot

            snapshot = session.query(WeeklySnapshot).filter(
                WeeklySnapshot.id == snapshot_id
            ).first()

        if not snapshot:
            raise ValueError(f"Snapshot {snapshot_id} not found")

        # Prepare report data
        report_data = self._prepare_report_data(snapshot, analysis_results)

        # Generate report based on format
        if format == 'markdown':
            return self._generate_markdown_report(snapshot, report_data)
        elif format == 'html':
            return self._generate_html_report(snapshot, report_data)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _prepare_report_data(
        self,
        snapshot: Any,
        analysis_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Prepare data for report template"""
        # Collect all insights
        all_insights = []

        if 'market_pulse' in analysis_results:
            all_insights.extend(analysis_results['market_pulse'].get('insights', []))

        if 'competition' in analysis_results:
            all_insights.extend(analysis_results['competition'].get('insights', []))

        if 'social_sentiment' in analysis_results:
            all_insights.extend(analysis_results['social_sentiment'].get('insights', []))

        if 'market_signals' in analysis_results:
            all_insights.extend(analysis_results['market_signals'].get('insights', []))

        # Sort insights by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        all_insights.sort(key=lambda x: priority_order.get(x.get('priority', 'medium'), 1))

        # Separate insights by category
        insights_by_category = {
            'market_pulse': [i for i in all_insights if i['category'] == 'market_pulse'],
            'competition': [i for i in all_insights if i['category'] == 'competition'],
            'social_sentiment': [i for i in all_insights if i['category'] == 'social_sentiment'],
            'market_signals': [i for i in all_insights if i['category'] == 'market_signals']
        }

        # Get actionable recommendations
        actionable = [i for i in all_insights if i.get('is_actionable', False)]

        return {
            'snapshot': snapshot,
            'analysis': analysis_results,
            'all_insights': all_insights,
            'insights_by_category': insights_by_category,
            'actionable_insights': actionable,
            'generated_at': datetime.now()
        }

    def _generate_markdown_report(
        self,
        snapshot: Any,
        report_data: Dict[str, Any]
    ) -> str:
        """Generate Markdown report"""
        template = self.env.get_template('report.md.j2')
        content = template.render(**report_data)

        # Save to file
        week_str = snapshot.week_start.strftime('%Y-%m-%d')
        filename = f"market_report_{week_str}.md"
        filepath = os.path.join(self.config.reports_dir, filename)

        os.makedirs(self.config.reports_dir, exist_ok=True)

        with open(filepath, 'w') as f:
            f.write(content)

        return filepath

    def _generate_html_report(
        self,
        snapshot: Any,
        report_data: Dict[str, Any]
    ) -> str:
        """Generate HTML report"""
        template = self.env.get_template('report.html.j2')
        content = template.render(**report_data)

        # Save to file
        week_str = snapshot.week_start.strftime('%Y-%m-%d')
        filename = f"market_report_{week_str}.html"
        filepath = os.path.join(self.config.reports_dir, filename)

        os.makedirs(self.config.reports_dir, exist_ok=True)

        with open(filepath, 'w') as f:
            f.write(content)

        return filepath

    # Template filters
    def _format_percentage(self, value: float, decimals: int = 1) -> str:
        """Format percentage value"""
        if value is None:
            return "N/A"
        return f"{value:.{decimals}f}%"

    def _format_number(self, value: float, decimals: int = 0) -> str:
        """Format number"""
        if value is None:
            return "N/A"
        return f"{value:,.{decimals}f}"

    def _trend_emoji(self, direction: str) -> str:
        """Get emoji for trend direction"""
        emojis = {
            'rising': '📈',
            'falling': '📉',
            'stable': '➡️',
            'up': '⬆️',
            'down': '⬇️'
        }
        return emojis.get(direction, '•')

    def _priority_badge(self, priority: str) -> str:
        """Get badge for priority level"""
        badges = {
            'high': '🔴',
            'medium': '🟡',
            'low': '🟢'
        }
        return badges.get(priority, '⚪')

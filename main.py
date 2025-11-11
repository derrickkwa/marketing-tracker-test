#!/usr/bin/env python3
"""
Heather's Heroes Market Tracker - Main Entry Point

This script orchestrates the weekly market data collection, analysis, and reporting.

Usage:
    python main.py [--week-start YYYY-MM-DD] [--format markdown|html]
"""

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import Config
from src.storage.database import Database
from src.collectors.trends import GoogleTrendsCollector
from src.collectors.social import SocialCollector
from src.collectors.ads import CompetitorAdCollector, MarketSignalsCollector
from src.analyzers.market_pulse import MarketPulseAnalyzer
from src.analyzers.competition import CompetitionAnalyzer
from src.analyzers.trends_analyzer import SocialSentimentAnalyzer, MarketSignalsAnalyzer
from src.reporting.generator import ReportGenerator


class MarketTracker:
    """Main market tracker orchestrator"""

    def __init__(self, config_path: str = None):
        """Initialize the market tracker"""
        print("=" * 60)
        print("  Heather's Heroes - Weekly Market Tracker")
        print("=" * 60)
        print()

        # Load configuration
        try:
            self.config = Config(config_path)
            print("✓ Configuration loaded")
        except Exception as e:
            print(f"✗ Configuration error: {e}")
            sys.exit(1)

        # Initialize database
        try:
            self.db = Database(self.config.database_path)
            print(f"✓ Database initialized: {self.config.database_path}")
        except Exception as e:
            print(f"✗ Database error: {e}")
            sys.exit(1)

        # Initialize collectors
        self.collectors = {
            'trends': GoogleTrendsCollector(self.config),
            'social': SocialCollector(self.config),
            'competitor_ads': CompetitorAdCollector(self.config),
            'market_signals': MarketSignalsCollector(self.config)
        }

        # Initialize analyzers
        self.analyzers = {
            'market_pulse': MarketPulseAnalyzer(self.config, self.db),
            'competition': CompetitionAnalyzer(self.config, self.db),
            'social_sentiment': SocialSentimentAnalyzer(self.config, self.db),
            'market_signals': MarketSignalsAnalyzer(self.config, self.db)
        }

        # Initialize report generator
        self.report_generator = ReportGenerator(self.config, self.db)

        print("✓ All components initialized")
        print()

    def run_weekly_collection(self, week_start: datetime = None):
        """
        Run weekly data collection and analysis

        Args:
            week_start: Start date for the week (defaults to last Monday)
        """
        # Determine week range
        if week_start is None:
            # Default to last Monday
            today = datetime.now()
            days_since_monday = today.weekday()
            week_start = today - timedelta(days=days_since_monday)

        # Set to start of day
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        week_end = week_start + timedelta(days=6, hours=23, minutes=59, seconds=59)

        print(f"📅 Collection Period: {week_start.strftime('%Y-%m-%d')} to {week_end.strftime('%Y-%m-%d')}")
        print()

        # Create weekly snapshot
        try:
            snapshot = self.db.create_weekly_snapshot(week_start, week_end)
            print(f"✓ Created snapshot ID: {snapshot.id}")
        except Exception as e:
            print(f"✗ Error creating snapshot: {e}")
            return None

        # Step 1: Collect data
        print("\n" + "=" * 60)
        print("STEP 1: DATA COLLECTION")
        print("=" * 60)

        collected_data = {}

        # Google Trends
        if self.collectors['trends'].is_configured():
            print("\n📊 Collecting Google Trends data...")
            try:
                trends_data = self.collectors['trends'].collect(week_start, week_end)
                if trends_data and 'trends' in trends_data:
                    self.db.add_trends_data(snapshot.id, trends_data['trends'])
                    collected_data['trends'] = trends_data
                    print(f"✓ Collected {len(trends_data['trends'])} trend data points")
                else:
                    print("⚠ No trends data collected")
            except Exception as e:
                print(f"✗ Error collecting trends: {e}")
        else:
            print("\n⊗ Google Trends collection disabled")

        # Social media
        if self.collectors['social'].is_configured():
            print("\n💬 Collecting social media data...")
            try:
                social_data = self.collectors['social'].collect(week_start, week_end)
                if social_data and 'social_data' in social_data:
                    self.db.add_social_data(snapshot.id, social_data['social_data'])
                    collected_data['social'] = social_data
                    print(f"✓ Collected {len(social_data['social_data'])} social data points")
                else:
                    print("⚠ No social data collected")
            except Exception as e:
                print(f"✗ Error collecting social data: {e}")
        else:
            print("\n⊗ Social media collection disabled")

        # Competitor ads
        if self.collectors['competitor_ads'].is_configured():
            print("\n📢 Collecting competitor ad data...")
            try:
                ad_data = self.collectors['competitor_ads'].collect(week_start, week_end)
                if ad_data and 'competitor_data' in ad_data:
                    self.db.add_competitor_data(snapshot.id, ad_data['competitor_data'])
                    collected_data['ads'] = ad_data
                    print(f"✓ Collected data for {len(ad_data['competitor_data'])} competitors")
                else:
                    print("⚠ No competitor ad data available (manual collection required)")
            except Exception as e:
                print(f"✗ Error collecting ad data: {e}")
        else:
            print("\n⊗ Competitor ad tracking disabled")

        # Market signals
        print("\n🔬 Collecting market signals...")
        try:
            signals_data = self.collectors['market_signals'].collect(week_start, week_end)
            if signals_data and 'market_signals' in signals_data:
                self.db.add_market_signals(snapshot.id, signals_data['market_signals'])
                collected_data['signals'] = signals_data
                print(f"✓ Collected {len(signals_data['market_signals'])} market signals")
            else:
                print("⚠ No market signals collected")
        except Exception as e:
            print(f"✗ Error collecting market signals: {e}")

        # Step 2: Analyze data
        print("\n" + "=" * 60)
        print("STEP 2: DATA ANALYSIS")
        print("=" * 60)

        analysis_results = {}

        # Market pulse analysis
        print("\n📊 Analyzing market pulse...")
        try:
            market_pulse = self.analyzers['market_pulse'].analyze(snapshot.id)
            analysis_results['market_pulse'] = market_pulse
            print(f"✓ Generated {len(market_pulse.get('insights', []))} market pulse insights")
        except Exception as e:
            print(f"✗ Error analyzing market pulse: {e}")

        # Competition analysis
        print("\n🏁 Analyzing competition...")
        try:
            trends = self.db.get_trends_for_snapshot(snapshot.id)
            competition = self.analyzers['competition'].analyze(snapshot.id, trends)
            analysis_results['competition'] = competition
            print(f"✓ Generated {len(competition.get('insights', []))} competition insights")
        except Exception as e:
            print(f"✗ Error analyzing competition: {e}")

        # Social sentiment analysis
        print("\n💬 Analyzing social sentiment...")
        try:
            social_sentiment = self.analyzers['social_sentiment'].analyze(snapshot.id)
            analysis_results['social_sentiment'] = social_sentiment
            print(f"✓ Generated {len(social_sentiment.get('insights', []))} social insights")
        except Exception as e:
            print(f"✗ Error analyzing social sentiment: {e}")

        # Market signals analysis
        print("\n🔬 Analyzing market signals...")
        try:
            market_signals = self.analyzers['market_signals'].analyze(snapshot.id)
            analysis_results['market_signals'] = market_signals
            print(f"✓ Generated {len(market_signals.get('insights', []))} signal insights")
        except Exception as e:
            print(f"✗ Error analyzing market signals: {e}")

        # Save insights to database
        print("\n💾 Saving insights to database...")
        try:
            all_insights = []
            for analyzer_name, results in analysis_results.items():
                if 'insights' in results:
                    all_insights.extend(results['insights'])

            for insight in all_insights:
                self.db.add_insight(snapshot.id, insight)

            print(f"✓ Saved {len(all_insights)} insights to database")
        except Exception as e:
            print(f"✗ Error saving insights: {e}")

        return snapshot, analysis_results

    def generate_report(self, snapshot, analysis_results, format='markdown'):
        """
        Generate weekly report

        Args:
            snapshot: Weekly snapshot object
            analysis_results: Analysis results dictionary
            format: 'markdown' or 'html'
        """
        print("\n" + "=" * 60)
        print("STEP 3: REPORT GENERATION")
        print("=" * 60)

        print(f"\n📝 Generating {format.upper()} report...")
        try:
            report_path = self.report_generator.generate_report(
                snapshot.id,
                analysis_results,
                format=format
            )
            print(f"✓ Report generated: {report_path}")
            return report_path
        except Exception as e:
            print(f"✗ Error generating report: {e}")
            return None


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Heather\'s Heroes Market Tracker - Weekly market intelligence'
    )
    parser.add_argument(
        '--week-start',
        type=str,
        help='Week start date (YYYY-MM-DD). Defaults to last Monday.'
    )
    parser.add_argument(
        '--format',
        type=str,
        choices=['markdown', 'html', 'both'],
        default='markdown',
        help='Report format (default: markdown)'
    )
    parser.add_argument(
        '--config',
        type=str,
        help='Path to config file (default: config.yaml)'
    )

    args = parser.parse_args()

    # Parse week start if provided
    week_start = None
    if args.week_start:
        try:
            week_start = datetime.strptime(args.week_start, '%Y-%m-%d')
        except ValueError:
            print(f"Invalid date format: {args.week_start}. Use YYYY-MM-DD")
            sys.exit(1)

    # Initialize tracker
    try:
        tracker = MarketTracker(args.config)
    except Exception as e:
        print(f"Failed to initialize tracker: {e}")
        sys.exit(1)

    # Run collection and analysis
    result = tracker.run_weekly_collection(week_start)

    if result is None:
        print("\n✗ Data collection failed")
        sys.exit(1)

    snapshot, analysis_results = result

    # Generate report(s)
    if args.format == 'both':
        tracker.generate_report(snapshot, analysis_results, 'markdown')
        tracker.generate_report(snapshot, analysis_results, 'html')
    else:
        tracker.generate_report(snapshot, analysis_results, args.format)

    print("\n" + "=" * 60)
    print("✓ WEEKLY MARKET TRACKING COMPLETE")
    print("=" * 60)
    print()


if __name__ == '__main__':
    main()

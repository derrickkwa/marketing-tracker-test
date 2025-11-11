"""Database connection and operations"""

import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy import create_engine, desc, and_
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager

from .models import (
    Base, WeeklySnapshot, TrendsData, SocialData,
    CompetitorData, MarketSignal, Insight
)


class Database:
    """Database manager for market tracker"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.engine = None
        self.SessionLocal = None
        self._initialize()

    def _initialize(self):
        """Initialize database connection"""
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        # Create engine
        self.engine = create_engine(
            f'sqlite:///{self.db_path}',
            connect_args={'check_same_thread': False}
        )

        # Create tables
        Base.metadata.create_all(bind=self.engine)

        # Create session factory
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )

    @contextmanager
    def get_session(self) -> Session:
        """Get database session context manager"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def create_weekly_snapshot(self, week_start: datetime, week_end: datetime) -> WeeklySnapshot:
        """Create a new weekly snapshot"""
        with self.get_session() as session:
            snapshot = WeeklySnapshot(
                week_start=week_start,
                week_end=week_end
            )
            session.add(snapshot)
            session.commit()
            session.refresh(snapshot)
            return snapshot

    def get_latest_snapshot(self) -> Optional[WeeklySnapshot]:
        """Get the most recent snapshot"""
        with self.get_session() as session:
            return session.query(WeeklySnapshot).order_by(
                desc(WeeklySnapshot.week_start)
            ).first()

    def get_snapshot_by_week(self, week_start: datetime) -> Optional[WeeklySnapshot]:
        """Get snapshot for a specific week"""
        with self.get_session() as session:
            return session.query(WeeklySnapshot).filter(
                WeeklySnapshot.week_start == week_start
            ).first()

    def get_recent_snapshots(self, num_weeks: int = 4) -> List[WeeklySnapshot]:
        """Get the most recent N snapshots"""
        with self.get_session() as session:
            return session.query(WeeklySnapshot).order_by(
                desc(WeeklySnapshot.week_start)
            ).limit(num_weeks).all()

    def add_trends_data(self, snapshot_id: int, trends_data: List[Dict[str, Any]]):
        """Add Google Trends data to a snapshot"""
        with self.get_session() as session:
            for data in trends_data:
                trend = TrendsData(
                    snapshot_id=snapshot_id,
                    keyword=data['keyword'],
                    category=data.get('category'),
                    interest_score=data.get('interest_score'),
                    week_over_week_change=data.get('week_over_week_change'),
                    three_week_avg=data.get('three_week_avg'),
                    share_of_search=data.get('share_of_search'),
                    raw_data=data.get('raw_data')
                )
                session.add(trend)

    def add_social_data(self, snapshot_id: int, social_data: List[Dict[str, Any]]):
        """Add social media data to a snapshot"""
        with self.get_session() as session:
            for data in social_data:
                social = SocialData(
                    snapshot_id=snapshot_id,
                    platform=data['platform'],
                    keyword=data['keyword'],
                    mention_count=data.get('mention_count', 0),
                    week_over_week_change=data.get('week_over_week_change'),
                    positive_mentions=data.get('positive_mentions', 0),
                    negative_mentions=data.get('negative_mentions', 0),
                    neutral_mentions=data.get('neutral_mentions', 0),
                    top_posts=data.get('top_posts'),
                    trending_topics=data.get('trending_topics'),
                    platform_data=data.get('platform_data')
                )
                session.add(social)

    def add_competitor_data(self, snapshot_id: int, competitor_data: List[Dict[str, Any]]):
        """Add competitor tracking data to a snapshot"""
        with self.get_session() as session:
            for data in competitor_data:
                competitor = CompetitorData(
                    snapshot_id=snapshot_id,
                    competitor_name=data['competitor_name'],
                    active_ads_count=data.get('active_ads_count', 0),
                    new_ads_count=data.get('new_ads_count', 0),
                    ad_themes=data.get('ad_themes'),
                    detected_prices=data.get('detected_prices'),
                    has_promotion=data.get('has_promotion', False),
                    promotion_details=data.get('promotion_details'),
                    social_mentions=data.get('social_mentions', 0),
                    sentiment_score=data.get('sentiment_score'),
                    share_of_search=data.get('share_of_search'),
                    notable_changes=data.get('notable_changes')
                )
                session.add(competitor)

    def add_market_signals(self, snapshot_id: int, signals: List[Dict[str, Any]]):
        """Add market signals to a snapshot"""
        with self.get_session() as session:
            for data in signals:
                signal = MarketSignal(
                    snapshot_id=snapshot_id,
                    signal_type=data['signal_type'],
                    signal_name=data['signal_name'],
                    interest_score=data.get('interest_score'),
                    week_over_week_change=data.get('week_over_week_change'),
                    trend_direction=data.get('trend_direction'),
                    related_keywords=data.get('related_keywords'),
                    context_data=data.get('context_data')
                )
                session.add(signal)

    def add_insight(self, snapshot_id: int, insight_data: Dict[str, Any]):
        """Add an insight to a snapshot"""
        with self.get_session() as session:
            insight = Insight(
                snapshot_id=snapshot_id,
                category=insight_data['category'],
                priority=insight_data.get('priority', 'medium'),
                title=insight_data['title'],
                description=insight_data.get('description'),
                supporting_data=insight_data.get('supporting_data'),
                is_actionable=insight_data.get('is_actionable', False),
                suggested_actions=insight_data.get('suggested_actions')
            )
            session.add(insight)

    def get_trends_for_snapshot(self, snapshot_id: int) -> List[TrendsData]:
        """Get all trends data for a snapshot"""
        with self.get_session() as session:
            return session.query(TrendsData).filter(
                TrendsData.snapshot_id == snapshot_id
            ).all()

    def get_competitor_history(self, competitor_name: str, num_weeks: int = 4) -> List[CompetitorData]:
        """Get historical data for a specific competitor"""
        with self.get_session() as session:
            snapshots = self.get_recent_snapshots(num_weeks)
            snapshot_ids = [s.id for s in snapshots]

            return session.query(CompetitorData).filter(
                and_(
                    CompetitorData.snapshot_id.in_(snapshot_ids),
                    CompetitorData.competitor_name == competitor_name
                )
            ).order_by(desc(CompetitorData.snapshot_id)).all()

    def get_keyword_trends_history(self, keyword: str, num_weeks: int = 4) -> List[TrendsData]:
        """Get historical trends for a specific keyword"""
        with self.get_session() as session:
            snapshots = self.get_recent_snapshots(num_weeks)
            snapshot_ids = [s.id for s in snapshots]

            return session.query(TrendsData).filter(
                and_(
                    TrendsData.snapshot_id.in_(snapshot_ids),
                    TrendsData.keyword == keyword
                )
            ).order_by(desc(TrendsData.snapshot_id)).all()

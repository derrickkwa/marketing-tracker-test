"""Database models for market tracker"""

from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean, JSON
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class WeeklySnapshot(Base):
    """Main weekly snapshot record"""
    __tablename__ = 'weekly_snapshots'

    id = Column(Integer, primary_key=True)
    week_start = Column(DateTime, nullable=False, unique=True, index=True)
    week_end = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    trends_data = relationship("TrendsData", back_populates="snapshot", cascade="all, delete-orphan")
    social_data = relationship("SocialData", back_populates="snapshot", cascade="all, delete-orphan")
    competitor_data = relationship("CompetitorData", back_populates="snapshot", cascade="all, delete-orphan")
    market_signals = relationship("MarketSignal", back_populates="snapshot", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<WeeklySnapshot(week_start='{self.week_start}')>"


class TrendsData(Base):
    """Google Trends data for keywords"""
    __tablename__ = 'trends_data'

    id = Column(Integer, primary_key=True)
    snapshot_id = Column(Integer, ForeignKey('weekly_snapshots.id'), nullable=False)
    keyword = Column(String(255), nullable=False, index=True)
    category = Column(String(100))  # 'brand', 'category', 'problem', 'solution', etc.

    # Trend metrics
    interest_score = Column(Float)  # 0-100 from Google Trends
    week_over_week_change = Column(Float)  # Percentage change
    three_week_avg = Column(Float)  # 3-week moving average

    # Share of Search (for brand/competitor keywords)
    share_of_search = Column(Float)  # Percentage of total search volume

    # Raw data
    raw_data = Column(JSON)  # Store full trend data

    snapshot = relationship("WeeklySnapshot", back_populates="trends_data")

    def __repr__(self):
        return f"<TrendsData(keyword='{self.keyword}', interest={self.interest_score})>"


class SocialData(Base):
    """Social media mentions and sentiment"""
    __tablename__ = 'social_data'

    id = Column(Integer, primary_key=True)
    snapshot_id = Column(Integer, ForeignKey('weekly_snapshots.id'), nullable=False)

    platform = Column(String(50), nullable=False)  # 'reddit', 'youtube', 'tiktok'
    keyword = Column(String(255), nullable=False, index=True)

    # Volume metrics
    mention_count = Column(Integer, default=0)
    week_over_week_change = Column(Float)

    # Sentiment (basic)
    positive_mentions = Column(Integer, default=0)
    negative_mentions = Column(Integer, default=0)
    neutral_mentions = Column(Integer, default=0)

    # Top content/discussions
    top_posts = Column(JSON)  # Store top posts/videos
    trending_topics = Column(JSON)  # Common themes

    # Platform-specific data
    platform_data = Column(JSON)  # Subreddit, video count, etc.

    snapshot = relationship("WeeklySnapshot", back_populates="social_data")

    def __repr__(self):
        return f"<SocialData(platform='{self.platform}', keyword='{self.keyword}')>"


class CompetitorData(Base):
    """Competitor activity tracking"""
    __tablename__ = 'competitor_data'

    id = Column(Integer, primary_key=True)
    snapshot_id = Column(Integer, ForeignKey('weekly_snapshots.id'), nullable=False)

    competitor_name = Column(String(255), nullable=False, index=True)

    # Ad activity (if available)
    active_ads_count = Column(Integer, default=0)
    new_ads_count = Column(Integer, default=0)
    ad_themes = Column(JSON)  # List of identified themes

    # Pricing
    detected_prices = Column(JSON)  # List of prices found
    has_promotion = Column(Boolean, default=False)
    promotion_details = Column(Text)

    # Social presence
    social_mentions = Column(Integer, default=0)
    sentiment_score = Column(Float)  # -1 to 1

    # Share of Search
    share_of_search = Column(Float)

    # Notable changes
    notable_changes = Column(JSON)  # List of significant changes

    snapshot = relationship("WeeklySnapshot", back_populates="competitor_data")

    def __repr__(self):
        return f"<CompetitorData(competitor='{self.competitor_name}')>"


class MarketSignal(Base):
    """Product and category micro-signals"""
    __tablename__ = 'market_signals'

    id = Column(Integer, primary_key=True)
    snapshot_id = Column(Integer, ForeignKey('weekly_snapshots.id'), nullable=False)

    signal_type = Column(String(100), nullable=False)  # 'training_ideology', 'behavior', 'product_category'
    signal_name = Column(String(255), nullable=False, index=True)

    # Signal strength
    interest_score = Column(Float)
    week_over_week_change = Column(Float)
    trend_direction = Column(String(20))  # 'rising', 'falling', 'stable'

    # Context
    related_keywords = Column(JSON)
    context_data = Column(JSON)

    snapshot = relationship("WeeklySnapshot", back_populates="market_signals")

    def __repr__(self):
        return f"<MarketSignal(type='{self.signal_type}', name='{self.signal_name}')>"


class Insight(Base):
    """Generated insights and recommendations"""
    __tablename__ = 'insights'

    id = Column(Integer, primary_key=True)
    snapshot_id = Column(Integer, ForeignKey('weekly_snapshots.id'), nullable=False)

    category = Column(String(100), nullable=False)  # 'market_pulse', 'competition', 'recommendation'
    priority = Column(String(20))  # 'high', 'medium', 'low'

    title = Column(String(500), nullable=False)
    description = Column(Text)

    # Supporting data
    supporting_data = Column(JSON)

    # Actionability
    is_actionable = Column(Boolean, default=False)
    suggested_actions = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Insight(category='{self.category}', priority='{self.priority}')>"

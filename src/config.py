"""Configuration management for the market tracker"""

import os
import yaml
from pathlib import Path
from typing import Dict, List, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration manager for market tracker"""

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(
                Path(__file__).parent.parent,
                'config.yaml'
            )

        self.config_path = config_path
        self.config = self._load_config()
        self._validate_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}\n"
                f"Please copy config.yaml.example to config.yaml and configure it."
            )

        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)

    def _validate_config(self):
        """Validate required configuration sections"""
        required_sections = ['brand', 'competitors', 'keywords', 'data_sources']
        for section in required_sections:
            if section not in self.config:
                raise ValueError(f"Missing required configuration section: {section}")

    # Brand configuration
    @property
    def brand_name(self) -> str:
        return self.config['brand']['name']

    @property
    def brand_keywords(self) -> List[str]:
        return self.config['brand'].get('keywords', [])

    # Competitor configuration
    @property
    def competitors(self) -> List[Dict[str, str]]:
        return self.config['competitors']

    def get_competitor_names(self) -> List[str]:
        return [comp['name'] for comp in self.competitors]

    # Keyword configuration
    @property
    def category_keywords(self) -> List[str]:
        return self.config['keywords'].get('category', [])

    @property
    def problem_keywords(self) -> List[str]:
        return self.config['keywords'].get('problems', [])

    @property
    def solution_keywords(self) -> List[str]:
        return self.config['keywords'].get('solutions', [])

    @property
    def training_ideology_keywords(self) -> List[str]:
        return self.config['keywords'].get('training_ideologies', [])

    # Data source configuration
    def is_enabled(self, source: str) -> bool:
        """Check if a data source is enabled"""
        return self.config['data_sources'].get(source, {}).get('enabled', False)

    def get_source_config(self, source: str) -> Dict[str, Any]:
        """Get configuration for a specific data source"""
        return self.config['data_sources'].get(source, {})

    # API Keys (from environment variables)
    @property
    def reddit_client_id(self) -> str:
        return os.getenv('REDDIT_CLIENT_ID', '')

    @property
    def reddit_client_secret(self) -> str:
        return os.getenv('REDDIT_CLIENT_SECRET', '')

    @property
    def reddit_user_agent(self) -> str:
        return os.getenv('REDDIT_USER_AGENT', 'MarketTracker/1.0')

    @property
    def youtube_api_key(self) -> str:
        return os.getenv('YOUTUBE_API_KEY', '')

    @property
    def meta_access_token(self) -> str:
        return os.getenv('META_ACCESS_TOKEN', '')

    # Storage configuration
    @property
    def database_path(self) -> str:
        db_path = self.config.get('storage', {}).get('database_path', 'data/market_tracker.db')
        # Make it absolute path
        if not os.path.isabs(db_path):
            db_path = os.path.join(Path(__file__).parent.parent, db_path)
        return db_path

    @property
    def reports_dir(self) -> str:
        reports_dir = self.config.get('storage', {}).get('reports_dir', 'reports')
        if not os.path.isabs(reports_dir):
            reports_dir = os.path.join(Path(__file__).parent.parent, reports_dir)
        return reports_dir

    # Analysis configuration
    @property
    def lookback_weeks(self) -> int:
        """Number of weeks to look back for comparisons"""
        return self.config.get('analysis', {}).get('lookback_weeks', 3)

    @property
    def significance_threshold(self) -> float:
        """Threshold for considering a change significant (as percentage)"""
        return self.config.get('analysis', {}).get('significance_threshold', 10.0)

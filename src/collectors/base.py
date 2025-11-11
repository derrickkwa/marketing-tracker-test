"""Base collector class for all data collectors"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any
from datetime import datetime


class BaseCollector(ABC):
    """Abstract base class for all data collectors"""

    def __init__(self, config):
        self.config = config
        self.name = self.__class__.__name__

    @abstractmethod
    def collect(self, week_start: datetime, week_end: datetime) -> Dict[str, Any]:
        """
        Collect data for the given week

        Args:
            week_start: Start of the week
            week_end: End of the week

        Returns:
            Dictionary containing collected data
        """
        pass

    @abstractmethod
    def is_configured(self) -> bool:
        """
        Check if this collector is properly configured

        Returns:
            True if configured, False otherwise
        """
        pass

    def log(self, message: str):
        """Log a message"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] [{self.name}] {message}")

    def calculate_percentage_change(self, current: float, previous: float) -> float:
        """Calculate percentage change between two values"""
        if previous == 0:
            return 100.0 if current > 0 else 0.0
        return ((current - previous) / previous) * 100

    def determine_trend_direction(self, change_percentage: float, threshold: float = 5.0) -> str:
        """
        Determine trend direction based on percentage change

        Args:
            change_percentage: The percentage change
            threshold: Minimum change to be considered rising/falling

        Returns:
            'rising', 'falling', or 'stable'
        """
        if change_percentage >= threshold:
            return 'rising'
        elif change_percentage <= -threshold:
            return 'falling'
        else:
            return 'stable'

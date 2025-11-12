from abc import ABC, abstractmethod
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)

class BaseStrategy(ABC):
    """Abstract base class for all trading strategies"""
    
    def __init__(self, name: str, params: Dict = None):
        self.name = name
        self.params = params or {}
        self.validate_params()
    
    @abstractmethod
    def check_signal(self, df):
        """
        Check for trading signal on OHLCV data
        
        Returns:
            'BUY', 'SHORT', or None
        """
        pass
    
    @abstractmethod
    def get_position_size(self, balance: float, atr: float) -> float:
        """
        Calculate position size based on account balance and ATR
        
        Args:
            balance: Account balance
            atr: Average True Range (volatility measure)
            
        Returns:
            Position size in base currency
        """
        pass
    
    def validate_params(self) -> bool:
        """Validate strategy parameters"""
        if not self.params:
            logger.warning(f"Strategy {self.name} has no parameters")
            return False
        return True
    
    def to_dict(self) -> Dict:
        """Convert strategy to dictionary"""
        return {
            'name': self.name,
            'params': self.params
        }
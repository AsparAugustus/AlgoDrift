import logging

logger = logging.getLogger(__name__)

class RiskManager:
    """Risk management and position sizing"""
    
    def __init__(
        self,
        risk_per_trade: float = 0.01,
        max_concurrent: int = 5,
        max_daily_loss_pct: float = 0.05,
        max_position_pct: float = 0.10,
    ):
        self.risk_per_trade = risk_per_trade  # 1% per trade
        self.max_concurrent = max_concurrent
        self.max_daily_loss_pct = max_daily_loss_pct  # 5% daily loss limit
        self.max_position_pct = max_position_pct  # 10% per position
    
    def calculate_position_size(
        self,
        balance: float,
        entry_price: float,
        stop_loss: float,
    ) -> float:
        """Calculate position size based on risk percentage"""
        risk_amount = balance * self.risk_per_trade
        stop_distance = abs(entry_price - stop_loss)
        
        if stop_distance == 0:
            return 0
        
        position_size = risk_amount / stop_distance
        logger.debug(f"Calculated position size: {position_size:.4f}")
        
        return position_size
    
    def validate_trade(
        self,
        position_size: float,
        balance: float,
        entry_price: float,
        current_positions: int = 0,
    ) -> bool:
        """Validate trade meets risk constraints"""
        # Check max position size
        position_value = position_size * entry_price
        max_position_value = balance * self.max_position_pct
        
        if position_value > max_position_value:
            logger.warning(f"Position ${position_value:.2f} exceeds max ${max_position_value:.2f}")
            return False
        
        # Check max concurrent positions
        if current_positions >= self.max_concurrent:
            logger.warning(f"Max concurrent positions ({self.max_concurrent}) reached")
            return False
        
        return True
    
    def calculate_stop_loss(
        self,
        entry_price: float,
        atr: float,
        is_long: bool = True,
        multiplier: float = 1.5,
    ) -> float:
        """Calculate ATR-based stop loss"""
        stop_distance = atr * multiplier
        
        if is_long:
            return entry_price - stop_distance
        else:
            return entry_price + stop_distance
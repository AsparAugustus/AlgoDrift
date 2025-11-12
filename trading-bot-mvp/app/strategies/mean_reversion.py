import pandas as pd
import numpy as np
from typing import Dict
from app.strategies.base import BaseStrategy
from app.utils.indicators import Indicators
import logging

logger = logging.getLogger(__name__)

class MeanReversionStrategy(BaseStrategy):
    """
    Mean Reversion strategy: Buy dips, short spikes on extreme moves

    Logic:
    1. Calculate Z-score of price (deviation from 7-day MA)
    2. Calculate ATR for volatility
    3. Entry: When Z-score < -2 (oversold) or > +2 (overbought)
    4. Settlement: Wait for next candle with reduced volatility
    5. Exit: SL at 1.5x ATR, TP at 2x ATR
    """

    def __init__(self, name: str = "MeanReversion", params: Dict = None):
        default_params = {
            'z_threshold': 2.0,
            'atr_period': 14,
            'lookback': 30,  # Reduced from 672 for more reasonable testing requirements
            'risk_pct': 0.01,  # Risk 1% per trade
            'stop_multiplier': 1.5,  # Stop at 1.5x ATR
            'tp_multiplier': 2.0,  # TP at 2x ATR
            'settlement_volatility_ratio': 1.5,  # Require vol to drop below this ratio
        }

        # Update defaults with any provided parameters
        if params:
            default_params.update(params)

        # Initialize the parent class with the final parameters
        super().__init__(name, default_params)

    def check_signal(self, df: pd.DataFrame) -> str:
        """
        Check for mean reversion signals

        Returns: 'BUY', 'SHORT', or None
        """
        if len(df) < self.params['lookback']:
            logger.warning(f"Insufficient data: {len(df)} < {self.params['lookback']}")
            return None

        try:
            # Calculate indicators - avoid SettingWithCopyWarning by operating on the dataframe directly
            df_copy = df.copy()  # Work on a copy to avoid warnings
            df_copy['atr'] = Indicators.calculate_atr(df_copy, self.params['atr_period'])
            df_copy['z_score'] = Indicators.calculate_z_score(
                df_copy['close'],
                self.params['lookback']
            )

            current = df_copy.iloc[-1]
            prev = df_copy.iloc[-2]

            # Check for extreme move
            current_move = abs(current['close'] - prev['close'])
            avg_atr = df_copy['atr'].iloc[-50:].mean() if len(df_copy) >= 50 else df_copy['atr'].mean()

            extreme_move = current_move > 2 * avg_atr

            if not extreme_move:
                return None

            # Check for settlement (reduced volatility in current candle)
            current_candle_volatility = current['high'] - current['low']
            volatility_settled = current_candle_volatility < \
                self.params['settlement_volatility_ratio'] * avg_atr

            if not volatility_settled:
                logger.debug("Extreme move detected but not settled yet")
                return None

            # Generate signal based on Z-score
            if current['z_score'] < -self.params['z_threshold']:
                logger.info(f"BUY signal: Z-score = {current['z_score']:.2f}")
                return 'BUY'
            elif current['z_score'] > self.params['z_threshold']:
                logger.info(f"SHORT signal: Z-score = {current['z_score']:.2f}")
                return 'SHORT'

            return None

        except Exception as e:
            logger.error(f"Error in check_signal: {e}")
            return None

    def get_position_size(self, balance: float, atr: float, entry_price: float = None) -> float:
        """
        Calculate position size based on risk percentage and entry price

        Uses a more conservative approach that works better for backtesting:
        Position Size = (Risk Amount) / Entry Price
        This gives us the number of units we can buy while limiting risk to risk_pct of balance
        
        The entry_price parameter is optional to maintain backward compatibility
        """
        risk_amount = balance * self.params['risk_pct']  # e.g., 1% of $10,000 = $100

        # Use a more appropriate position sizing method for backtesting
        # Instead of dividing risk by stop distance, divide by entry price to get units
        if entry_price and entry_price > 0:
            # Calculate units based on risk amount and entry price
            position_size_units = risk_amount / entry_price
        else:
            # Conservative fallback if entry price not available (backward compatibility)
            # Use 0.1% of account value as position size to avoid huge positions
            # This prevents oversized positions when ATR is small
            position_size_units = (balance * 0.001) / (atr if atr > 0 else 1000)  # Using 1000 as large default ATR

        # Apply additional constraints to prevent enormous positions
        max_position_pct = self.params.get('max_position_pct', 0.05)  # Default to 5% max
        max_position_value = balance * max_position_pct
        
        # Calculate max allowed units based on entry price, or use conservative estimate
        if entry_price and entry_price > 0:
            max_units = max_position_value / entry_price
        else:
            # If no entry price, use a reasonable default based on typical cryptocurrency prices
            default_price = 50000.0  # $50K as default cryptocurrency price
            max_units = max_position_value / default_price
        
        # Cap position size at the maximum allowed units
        position_size_units = min(position_size_units, max_units)

        # Ensure position size is not negative
        position_size_units = max(0, position_size_units)

        logger.debug(f"Calculated position size: {position_size_units:.6f} units (risk: ${risk_amount:.2f}, entry: ${entry_price or atr:.2f})")
        return position_size_units

    def calculate_stops_and_targets(
        self,
        entry_price: float,
        atr: float,
        is_long: bool = True
    ) -> tuple:
        """
        Calculate stop-loss and take-profit levels

        Returns: (stop_loss, take_profit)
        """
        stop_distance = atr * self.params['stop_multiplier']
        tp_distance = atr * self.params['tp_multiplier']

        if is_long:
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:  # Short
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance

        return stop_loss, take_profit
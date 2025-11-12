import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class Indicators:
    """Technical indicator calculations"""
    
    @staticmethod
    def calculate_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Calculate Average True Range (ATR)
        
        ATR = SMA of True Range over N periods
        TR = max(H-L, |H-PC|, |L-PC|)
        
        Args:
            df: OHLCV DataFrame
            period: ATR period (default 14)
            
        Returns:
            pd.Series with ATR values
        """
        high = df['high'].astype(float)
        low = df['low'].astype(float)
        close = df['close'].astype(float)
        
        # Calculate True Range
        tr1 = high - low
        tr2 = (high - close.shift(1)).abs()
        tr3 = (low - close.shift(1)).abs()
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Calculate ATR as SMA of TR
        atr = tr.rolling(window=period).mean()
        
        logger.debug(f"Calculated ATR with period {period}")
        return atr
    
    @staticmethod
    def calculate_sma(series: pd.Series, period: int) -> pd.Series:
        """
        Calculate Simple Moving Average
        
        Args:
            series: Price series
            period: MA period
            
        Returns:
            pd.Series with SMA values
        """
        return series.rolling(window=period).mean()
    
    @staticmethod
    def calculate_stddev(series: pd.Series, period: int) -> pd.Series:
        """
        Calculate Standard Deviation
        
        Args:
            series: Price series
            period: Period
            
        Returns:
            pd.Series with STD values
        """
        return series.rolling(window=period).std()
    
    @staticmethod
    def calculate_z_score(series: pd.Series, period: int) -> pd.Series:
        """
        Calculate Z-Score (price deviation from moving average in standard deviations)
        
        Z-Score = (Close - SMA) / StdDev
        
        Args:
            series: Price series
            period: Period for MA and StdDev
            
        Returns:
            pd.Series with Z-Score values
        """
        sma = series.rolling(window=period).mean()
        std = series.rolling(window=period).std()
        
        # Avoid division by zero
        z_score = np.where(std != 0, (series - sma) / std, 0)
        
        return pd.Series(z_score, index=series.index)
    
    @staticmethod
    def calculate_rsi(series: pd.Series, period: int = 14) -> pd.Series:
        """
        Calculate Relative Strength Index
        
        RSI = 100 - (100 / (1 + RS))
        RS = avg_gain / avg_loss
        
        Args:
            series: Price series
            period: RSI period (default 14)
            
        Returns:
            pd.Series with RSI values (0-100)
        """
        delta = series.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        # Avoid division by zero
        rs = np.where(loss != 0, gain / loss, 0)
        rsi = 100 - (100 / (1 + rs))
        
        return pd.Series(rsi, index=series.index)
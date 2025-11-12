import pandas as pd
import json
import os
from datetime import datetime, timedelta
from typing import Optional, Dict
from app.config import Config
import ccxt
import logging

logger = logging.getLogger(__name__)

class DataFetcher:
    """Fetch, validate, and cache OHLCV data from exchanges"""
    
    def __init__(self):
        self.exchange = ccxt.mexc({
            'apiKey': Config.MEXC_API_KEY,
            'secret': Config.MEXC_API_SECRET,
            'enableRateLimit': True,
        })
        self.cache_ttl = 300  # 5 minutes
        self._cache: Dict[str, tuple] = {}  # {key: (data, timestamp)}
    
    def fetch_ohlcv(
        self, 
        symbol: str, 
        timeframe: str = '15m', 
        limit: int = 100
    ) -> pd.DataFrame:
        """
        Fetch OHLCV data from MEXC exchange
        
        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            timeframe: Timeframe (e.g., '15m', '1h', '1d')
            limit: Number of candles to fetch
            
        Returns:
            pandas.DataFrame with columns: timestamp, open, high, low, close, volume
        """
        try:
            ohlcv_list = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            
            df = pd.DataFrame(
                ohlcv_list,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            
            # Validate
            if not self.validate_ohlcv(df):
                logger.error(f"OHLCV validation failed for {symbol} {timeframe}")
                raise ValueError("Invalid OHLCV data")
            
            logger.info(f"Fetched {len(df)} candles for {symbol} {timeframe}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching OHLCV: {e}")
            raise
    
    @staticmethod
    def validate_ohlcv(df: pd.DataFrame) -> bool:
        """
        Validate OHLCV DataFrame for data integrity
        
        Returns:
            True if valid, False otherwise
        """
        if df.empty:
            return False
        
        # Check for NaN values
        if df.isnull().any().any():
            logger.warning("OHLCV contains NaN values")
            return False
        
        # Check that high >= max(open, close) and low <= min(open, close)
        for idx, row in df.iterrows():
            if row['high'] < row['low']:
                logger.warning(f"Candle {idx}: high < low")
                return False
            if row['high'] < max(row['open'], row['close']):
                logger.warning(f"Candle {idx}: high < max(open, close)")
                return False
            if row['low'] > min(row['open'], row['close']):
                logger.warning(f"Candle {idx}: low > min(open, close)")
                return False
        
        return True
    
    def cache_to_file(self, df: pd.DataFrame, filepath: str) -> None:
        """Save OHLCV DataFrame to JSON file"""
        # Convert DataFrame to dict and save with json module to preserve types
        import json
        cache_data = {
            'columns': df.columns.tolist(),
            'data': df.values.tolist()
        }
        with open(filepath, 'w') as f:
            json.dump(cache_data, f)
        logger.info(f"Cached OHLCV to {filepath}")
    
    def load_from_cache(self, filepath: str) -> Optional[pd.DataFrame]:
        """Load OHLCV DataFrame from JSON file"""
        if not os.path.exists(filepath):
            return None
        
        try:
            import json
            with open(filepath, 'r') as f:
                cache_data = json.load(f)
            
            df = pd.DataFrame(cache_data['data'], columns=cache_data['columns'])
            
            # Ensure correct data types by converting them explicitly
            df = df.astype({
                'timestamp': 'int64',
                'open': 'float64',
                'high': 'float64',
                'low': 'float64',
                'close': 'float64',
                'volume': 'float64'
            })
            
            logger.info(f"Loaded OHLCV from cache {filepath}")
            return df
        except Exception as e:
            logger.error(f"Error loading cache: {e}")
            return None
    
    def get_ohlcv(
        self,
        symbol: str,
        timeframe: str = '15m',
        limit: int = 100,
        cache_dir: str = './cache'
    ) -> pd.DataFrame:
        """
        Get OHLCV data, using cache if available and fresh
        
        Args:
            symbol: Trading pair
            timeframe: Timeframe
            limit: Number of candles
            cache_dir: Directory to store cache files
            
        Returns:
            pandas.DataFrame
        """
        os.makedirs(cache_dir, exist_ok=True)
        cache_key = f"{symbol.replace('/', '_')}_{timeframe}"
        cache_path = os.path.join(cache_dir, f"{cache_key}.json")
        
        # Check memory cache first
        if cache_key in self._cache:
            data, timestamp = self._cache[cache_key]
            if (datetime.now() - timestamp).total_seconds() < self.cache_ttl:
                logger.info(f"Using memory cache for {cache_key}")
                return data
        
        # Check file cache
        if os.path.exists(cache_path):
            file_time = datetime.fromtimestamp(os.path.getmtime(cache_path))
            if (datetime.now() - file_time).total_seconds() < self.cache_ttl:
                df = self.load_from_cache(cache_path)
                if df is not None:
                    self._cache[cache_key] = (df, datetime.now())
                    return df
        
        # Fetch fresh data
        df = self.fetch_ohlcv(symbol, timeframe, limit)
        
        # Cache it
        self.cache_to_file(df, cache_path)
        self._cache[cache_key] = (df, datetime.now())
        
        return df
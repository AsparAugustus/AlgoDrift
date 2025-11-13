import pytest
import pandas as pd
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
from app.data.fetcher import DataFetcher
from tests.fixtures.sample_ohlcv_data import SAMPLE_OHLCV

class TestDataFetcher:
    """Tests for OHLCV data fetching and validation"""
    
    @pytest.fixture
    def fetcher(self):
        """Initialize fetcher for each test"""
        # Create a fetcher instance with a mocked exchange
        with patch('app.data.fetcher.ccxt.mexc') as mock_mexc:
            mock_exchange = Mock()
            mock_exchange.id = 'mexc'
            mock_mexc.return_value = mock_exchange
            
            fetcher = DataFetcher()
            # Set the exchange to our mock manually
            fetcher.exchange = mock_exchange
            return fetcher
    
    def test_fetch_ohlcv_returns_dataframe(self, fetcher):
        """fetch_ohlcv should return pandas DataFrame"""
        # Mock the exchange's fetch_ohlcv method to return sample data
        fetcher.exchange.fetch_ohlcv.return_value = SAMPLE_OHLCV
        
        df = fetcher.fetch_ohlcv('BTC/USDT', '15m', limit=10)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert all(col in df.columns for col in ['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    
    def test_fetch_ohlcv_dataframe_has_correct_dtypes(self, fetcher):
        """DataFrame columns should have correct data types"""
        # Mock the exchange's fetch_ohlcv method to return sample data
        fetcher.exchange.fetch_ohlcv.return_value = SAMPLE_OHLCV
        
        df = fetcher.fetch_ohlcv('BTC/USDT', '15m', limit=10)
        
        assert df['timestamp'].dtype == 'int64'
        assert df['open'].dtype == 'float64'
        assert df['high'].dtype == 'float64'
        assert df['low'].dtype == 'float64'
        assert df['close'].dtype == 'float64'
        assert df['volume'].dtype == 'float64'
    
    def test_fetch_ohlcv_data_is_sorted_chronologically(self, fetcher):
        """OHLCV data should be sorted by timestamp (ascending)"""
        # Create sample data with timestamps
        sample_data = []
        base_time = 1699600200000
        for i in range(100):
            sample_data.append([base_time + i*300000, 43000+i, 43100+i, 42900+i, 43050+i, 1000])
        
        fetcher.exchange.fetch_ohlcv.return_value = sample_data
        
        df = fetcher.fetch_ohlcv('BTC/USDT', '15m', limit=100)
        
        assert df['timestamp'].is_monotonic_increasing
    
    def test_validate_ohlcv_detects_missing_values(self):
        """Validation should flag NaN values in OHLCV"""
        invalid_df = pd.DataFrame({
            'timestamp': [1, 2, 3],
            'open': [100, None, 102],
            'high': [101, 102, 103],
            'low': [99, 100, 101],
            'close': [100.5, 101.5, 102.5],
            'volume': [1000, 1000, 1000]
        })
        
        assert DataFetcher.validate_ohlcv(invalid_df) is False
    
    def test_validate_ohlcv_detects_invalid_candlesticks(self):
        """Validation should flag candles where low > high"""
        invalid_df = pd.DataFrame({
            'timestamp': [1, 2, 3],
            'open': [100, 101, 102],
            'high': [99, 102, 103],  # high < open (invalid)
            'low': [99, 100, 101],
            'close': [100.5, 101.5, 102.5],
            'volume': [1000, 1000, 1000]
        })
        
        assert DataFetcher.validate_ohlcv(invalid_df) is False
    
    def test_cache_ohlcv_to_json_creates_file(self, fetcher, tmp_path):
        """Cache should save OHLCV to JSON file"""
        df = pd.DataFrame(SAMPLE_OHLCV, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        cache_path = tmp_path / "cache.json"
        
        fetcher.cache_to_file(df, str(cache_path))
        
        assert cache_path.exists()
        with open(cache_path) as f:
            cached_data = json.load(f)
        # cached_data is a dict with 'columns' and 'data' keys
        # We want to check that the length of the data array matches the DataFrame
        assert len(cached_data['data']) == len(df)
    
    def test_load_cache_from_json_returns_dataframe(self, fetcher, tmp_path):
        """Load cache should return valid DataFrame"""
        original_df = pd.DataFrame(SAMPLE_OHLCV, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # Debug: print the original dataframe
        print(f"Original DataFrame columns: {original_df.columns.tolist()}")
        print(f"Original DataFrame dtypes: {original_df.dtypes}")
        print(f"Original DataFrame: {original_df}")
        
        cache_path = tmp_path / "cache.json"
        fetcher.cache_to_file(original_df, str(cache_path))
        
        # Debug: Check the file directly
        with open(cache_path, 'r') as f:
            raw_content = f.read()
        print(f"Raw cache content: {raw_content}")
        
        loaded_df = fetcher.load_from_cache(str(cache_path))
        
        print(f"Loaded DataFrame: {loaded_df}")
        if loaded_df is not None:
            print(f"Loaded DataFrame columns: {loaded_df.columns.tolist()}")
            print(f"Loaded DataFrame dtypes: {loaded_df.dtypes}")
        
        assert isinstance(loaded_df, pd.DataFrame)
        assert len(loaded_df) == len(original_df)
        pd.testing.assert_frame_equal(original_df, loaded_df)
    
    def test_get_ohlcv_uses_cache_if_available(self, fetcher, mocker, tmp_path):
        """get_ohlcv should use cached data if file exists and is fresh"""
        # The get_ohlcv method creates cache files with a specific naming convention
        cache_filename = "BTC_USDT_15m.json"  # This is how get_ohlcv creates the filename
        cache_path = tmp_path / cache_filename
        df = pd.DataFrame(SAMPLE_OHLCV, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        fetcher.cache_to_file(df, str(cache_path))
        
        # Mock exchange fetch to verify cache is used instead
        mock_fetch = mocker.patch.object(fetcher.exchange, 'fetch_ohlcv')
        
        result = fetcher.get_ohlcv('BTC/USDT', '15m', cache_dir=str(tmp_path))
        
        assert mock_fetch.call_count == 0  # Fetch should NOT be called
        assert isinstance(result, pd.DataFrame)
    
    def test_get_ohlcv_fetches_fresh_data_if_cache_stale(self, fetcher):
        """get_ohlcv should fetch from exchange if cache older than TTL"""
        # This test verifies cache expiry logic
        fetcher.cache_ttl = 0.1  # 0.1 seconds to make test run quickly
        
        # Mock the exchange's fetch_ohlcv method to return sample data
        fetcher.exchange.fetch_ohlcv.return_value = SAMPLE_OHLCV
        
        # First call - should fetch fresh data
        result1 = fetcher.get_ohlcv('BTC/USDT', '15m')
        assert len(result1) > 0
        
        # Wait for cache to expire
        import time
        time.sleep(0.2)  # More than cache TTL
        
        # Second call - should fetch fresh data again
        result2 = fetcher.get_ohlcv('BTC/USDT', '15m')
        
        # Verify fetch was called twice (once for each call)
        assert fetcher.exchange.fetch_ohlcv.call_count >= 2
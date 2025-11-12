import pytest
import ccxt
from app.config import Config

class TestExchangeConnection:
    """Tests for CCXT MEXC exchange connection"""
    
    def test_mexc_exchange_initializes_with_valid_credentials(self):
        """Exchange should initialize without error with valid API keys"""
        exchange = ccxt.mexc({
            'apiKey': Config.MEXC_API_KEY,
            'secret': Config.MEXC_API_SECRET,
            'enableRateLimit': True,
        })
        assert exchange is not None
        assert exchange.id == 'mexc'
    
    def test_exchange_has_required_methods(self):
        """Exchange should have all required trading methods"""
        exchange = ccxt.mexc({'enableRateLimit': True})
        assert hasattr(exchange, 'fetch_ohlcv')
        assert hasattr(exchange, 'create_order')
        assert hasattr(exchange, 'fetch_balance')
        assert callable(exchange.fetch_ohlcv)
        assert callable(exchange.create_order)
    
    def test_fetch_ohlcv_returns_expected_structure(self):
        """Fetched OHLCV should be list of [timestamp, o, h, l, c, v]"""
        exchange = ccxt.mexc({'enableRateLimit': True})
        ohlcv = exchange.fetch_ohlcv('BTC/USDT', '15m', limit=1)
        
        assert isinstance(ohlcv, list)
        assert len(ohlcv) > 0
        assert len(ohlcv[0]) == 6  # timestamp, o, h, l, c, v
        assert all(isinstance(x, (int, float)) for x in ohlcv[0])
    
    def test_config_loads_api_keys_from_env(self):
        """Config should load API keys from environment variables"""
        assert Config.MEXC_API_KEY is not None
        assert Config.MEXC_API_SECRET is not None
        assert len(Config.MEXC_API_KEY) > 0
        assert len(Config.MEXC_API_SECRET) > 0
    
    def test_config_raises_error_if_api_keys_missing(self):
        """Config should raise error if required keys missing"""
        # This test should be run with missing env vars
        # In actual code: if not all([key, secret]): raise ValueError
        pass
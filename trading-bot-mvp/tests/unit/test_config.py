import pytest
import os
from unittest import mock
from app.config import Config


class TestConfig:
    """Tests for configuration management with testnet support"""
    
    def test_config_loads_default_values(self):
        """Config should load default values when env vars are not set"""
        # Test without any environment variables
        with mock.patch.dict(os.environ, {}, clear=True):
            # Reload config to test defaults
            from importlib import reload
            import app.config
            reload(app.config)
            from app.config import Config as TestConfig
            
            # Check default values
            assert TestConfig.DATABASE_URL == 'sqlite:///trading_bot.db'
            assert TestConfig.LOG_LEVEL == 'INFO'
    
    def test_config_loads_hype_testnet_keys(self):
        """Config should load Hype testnet keys when available"""
        env_vars = {
            'MEXC_API_KEY': 'test_mexc_key',
            'MEXC_API_SECRET': 'test_mexc_secret',
            'GEMINI_API_KEY': 'test_gemini_key',
            'HYPE_TESTNET_ACCOUNT_ADDRESS': '0xtest_address',
            'HYPE_TESTNET_PRIVATE_KEY': '0xtest_private_key',
            'DATABASE_URL': 'sqlite:///test.db',
            'LOG_LEVEL': 'DEBUG'
        }
        
        with mock.patch.dict(os.environ, env_vars):
            # Reload config to test with env vars
            from importlib import reload
            import app.config
            reload(app.config)
            from app.config import Config as TestConfig
            
            # Check that Hype testnet keys are loaded
            assert TestConfig.HYPE_TESTNET_ACCOUNT_ADDRESS == '0xtest_address'
            assert TestConfig.HYPE_TESTNET_PRIVATE_KEY == '0xtest_private_key'
    
    def test_config_has_required_keys_validation(self):
        """Config should validate required keys including testnet keys"""
        env_vars = {
            'MEXC_API_KEY': 'test_mexc_key',
            'MEXC_API_SECRET': 'test_mexc_secret',
            'GEMINI_API_KEY': 'test_gemini_key',
            'HYPE_TESTNET_ACCOUNT_ADDRESS': '0xtest_address',
            'HYPE_TESTNET_PRIVATE_KEY': '0xtest_private_key',
        }
        
        with mock.patch.dict(os.environ, env_vars):
            from importlib import reload
            import app.config
            reload(app.config)
            from app.config import Config as TestConfig
            
            # Should not raise validation error when all required keys are present
            TestConfig.validate()
            assert True  # If we reach here, validation passed
    
    def test_config_validation_fails_without_required_keys(self):
        """Config validation should fail without required keys"""
        # Test by directly manipulating the config attributes
        from app.config import Config
        original_values = {
            'MEXC_API_KEY': Config.MEXC_API_KEY,
            'MEXC_API_SECRET': Config.MEXC_API_SECRET,
            'GEMINI_API_KEY': Config.GEMINI_API_KEY,
            'TESTNET_MODE': Config.TESTNET_MODE
        }
        
        # Temporarily set required keys to None
        Config.MEXC_API_KEY = None
        Config.MEXC_API_SECRET = None
        Config.GEMINI_API_KEY = None
        Config.TESTNET_MODE = False
        
        try:
            with pytest.raises(ValueError, match="Missing required environment variables"):
                Config.validate()
        finally:
            # Restore original values
            for key, value in original_values.items():
                setattr(Config, key, value)

    def test_config_validation_fails_without_testnet_keys_when_enabled(self):
        """Config validation should fail without testnet keys when testnet mode is enabled"""
        # Test by directly manipulating the config attributes
        from app.config import Config
        original_values = {
            'MEXC_API_KEY': Config.MEXC_API_KEY,
            'MEXC_API_SECRET': Config.MEXC_API_SECRET,
            'GEMINI_API_KEY': Config.GEMINI_API_KEY,
            'HYPE_TESTNET_ACCOUNT_ADDRESS': Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
            'HYPE_TESTNET_PRIVATE_KEY': Config.HYPE_TESTNET_PRIVATE_KEY,
            'TESTNET_MODE': Config.TESTNET_MODE
        }
        
        # Set base keys but not testnet keys, with testnet mode enabled
        Config.MEXC_API_KEY = 'test_mexc_key'
        Config.MEXC_API_SECRET = 'test_mexc_secret'
        Config.GEMINI_API_KEY = 'test_gemini_key'
        Config.HYPE_TESTNET_ACCOUNT_ADDRESS = None
        Config.HYPE_TESTNET_PRIVATE_KEY = None
        Config.TESTNET_MODE = True
        
        try:
            with pytest.raises(ValueError, match="Missing required environment variables"):
                Config.validate()
        finally:
            # Restore original values
            for key, value in original_values.items():
                setattr(Config, key, value)
    
    def test_config_validation_with_testnet_mode_false(self):
        """Config validation should only require base keys when testnet_mode is false"""
        # Only set the base required keys, not testnet keys
        env_vars = {
            'MEXC_API_KEY': 'test_mexc_key',
            'MEXC_API_SECRET': 'test_mexc_secret',
            'GEMINI_API_KEY': 'test_gemini_key',
            'TESTNET_MODE': 'false'
        }
        with mock.patch.dict(os.environ, env_vars):
            from importlib import reload
            import app.config
            reload(app.config)
            from app.config import Config as TestConfig
            
            # Should not raise validation error when base keys are present and testnet mode is false
            TestConfig.validate()
            assert True  # If we reach here, validation passed
    
    def test_config_with_mixed_keys(self):
        """Config should handle mixed production and testnet keys"""
        env_vars = {
            'MEXC_API_KEY': 'prod_mexc_key',
            'MEXC_API_SECRET': 'prod_mexc_secret',
            'GEMINI_API_KEY': 'prod_gemini_key',
            'HYPERLIQUID_ACCOUNT_ADDRESS': 'prod_hyperliquid_address',
            'HYPERLIQUID_PRIVATE_KEY': 'prod_hyperliquid_private',
            'HYPE_TESTNET_ACCOUNT_ADDRESS': 'test_address',
            'HYPE_TESTNET_PRIVATE_KEY': 'test_private',
            'DATABASE_URL': 'sqlite:///trading_bot.db',
            'LOG_LEVEL': 'INFO'
        }
        
        with mock.patch.dict(os.environ, env_vars):
            from importlib import reload
            import app.config
            reload(app.config)
            from app.config import Config as TestConfig
            
            # All keys should be loaded
            assert TestConfig.MEXC_API_KEY == 'prod_mexc_key'
            assert TestConfig.HYPERLIQUID_ACCOUNT_ADDRESS == 'prod_hyperliquid_address'
            assert TestConfig.HYPE_TESTNET_ACCOUNT_ADDRESS == 'test_address'
            assert TestConfig.HYPE_TESTNET_PRIVATE_KEY == 'test_private'
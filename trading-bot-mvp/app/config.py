import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration from environment variables"""
    # MEXC exchange keys
    MEXC_API_KEY = os.getenv('MEXC_API_KEY')
    MEXC_API_SECRET = os.getenv('MEXC_API_SECRET')
    
    # Gemini AI key
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Hyperliquid production keys
    HYPERLIQUID_ACCOUNT_ADDRESS = os.getenv('HYPERLIQUID_ACCOUNT_ADDRESS')
    HYPERLIQUID_PRIVATE_KEY = os.getenv('HYPERLIQUID_PRIVATE_KEY')
    
    # Hype testnet keys
    HYPE_TESTNET_ACCOUNT_ADDRESS = os.getenv('HYPE_TESTNET_ACCOUNT_ADDRESS')
    HYPE_TESTNET_PRIVATE_KEY = os.getenv('HYPE_TESTNET_PRIVATE_KEY')
    
    # General settings
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///trading_bot.db')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    TESTNET_MODE = os.getenv('TESTNET_MODE', 'false').lower() == 'true'

    # Validation on startup
    @classmethod
    def validate(cls):
        required_keys = ['MEXC_API_KEY', 'MEXC_API_SECRET', 'GEMINI_API_KEY']
        
        # Add testnet keys to required if in testnet mode
        if cls.TESTNET_MODE:
            required_keys.extend(['HYPE_TESTNET_ACCOUNT_ADDRESS', 'HYPE_TESTNET_PRIVATE_KEY'])
        
        missing = [key for key in required_keys if not getattr(cls, key, None)]
        if missing:
            raise ValueError(f"Missing required environment variables: {missing}")
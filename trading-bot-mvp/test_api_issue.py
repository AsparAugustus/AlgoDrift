#!/usr/bin/env python3
"""
Test script to reproduce the 422 error when placing orders via the API
"""
import asyncio
import json
import logging
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config

# Set up logging to see all messages
logging.basicConfig(level=logging.INFO)

def test_order_placement():
    """Test order placement to reproduce the 422 error"""
    print("Testing order placement with HyperliquidAPI...")
    
    # Create API instance with testnet mode
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    print(f"API initialized with address: {api.account_address[:15]}...")
    print(f"Using testnet: {api.testnet}")
    print(f"Base URL: {api.base_url}")
    
    try:
        # Try placing a simple order
        result = api.place_order(
            symbol="BTC/USDC",
            side="BUY",
            quantity=0.001,
            order_type="limit",
            price=40000.0
        )
        print("Order placed successfully!")
        print(f"Result: {result}")
        
    except Exception as e:
        print(f"Error placing order: {e}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()

def test_sign_action():
    """Test the signing method directly"""
    print("\nTesting the signing method...")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Create a sample action
    nonce = 1234567890
    action = {
        "type": "order",
        "order": {
            "asset": "BTC",
            "isBuy": True,
            "reduceOnly": False,
            "limitPx": 40000.0,
            "sz": 0.001,
            "orderType": {"limit": {"tif": "Gtc"}},
            "aon": False
        }
    }
    
    try:
        signature_data = api._sign_action(action, nonce)
        print("Action signing successful!")
        print(f"Signature: {signature_data['signature'][:20]}...")
        print(f"Timestamp: {signature_data['timestamp']}")
    except Exception as e:
        print(f"Error in signing action: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_sign_action()
    test_order_placement()
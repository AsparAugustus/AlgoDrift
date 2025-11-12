#!/usr/bin/env python3
"""
Investigate testnet account setup requirements
"""
import time
import json
import requests
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config


def check_testnet_account_status():
    """Check account status and see if there are any setup requirements"""
    print("=== Checking Testnet Account Status ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Check if account is properly initialized for trading
    print(f"Account: {api.account_address}")
    
    # Get account state - maybe need to call clearinghouseState first
    info_url = f"{api.base_url}/info"
    
    # Try various info calls to understand account state
    calls_to_try = [
        {"type": "clearinghouseState", "user": api.account_address},
        {"type": "user", "user": api.account_address},  # Try generic user call
        {"type": "metaAndAssetCtxs"},  # Get market info
        {"type": "spotMetaAndAssetCtxs"},  # Get spot market info
    ]
    
    for i, call in enumerate(calls_to_try):
        print(f"\n{i+1}. Trying info call: {call['type']}")
        try:
            response = requests.post(info_url, json=call)
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   Success - Keys: {list(data.keys()) if isinstance(data, dict) else 'data type varies'}")
                if 'assetPositions' in data:
                    print(f"   Asset positions: {len(data.get('assetPositions', []))}")
                if 'marginSummary' in data:
                    print(f"   Margin summary: {data['marginSummary']}")
            else:
                print(f"   Failed: {response.text}")
        except Exception as e:
            print(f"   Exception: {e}")
    
    print(f"\n=== Now Testing Exchange Endpoint Again ===")
    # Try the exchange endpoint one more time with debug info
    exchange_url = f"{api.base_url}/exchange"
    
    # Create a simple action that should be valid
    payload = {
        "action": {
            "type": "order",
            "orders": [{
                "a": 0,  # BTC
                "b": True,  # buy
                "p": "100",  # price
                "s": "0.0001",  # size
                "r": False,  # reduce only
                "t": {"limit": {"tif": "Gtc"}}  # time in force
            }],
            "grouping": "na"
        },
        "nonce": int(time.time() * 1000),
        "signature": "0x56f912f14d0e472839a20812f48e342a8844a99d03c4a90e23b43c37f48d2a062556c652348849b423489337a934839348393483934839348393483934839348"  # Mock signature
    }
    
    print("Sending order request with mock signature...")
    response = requests.post(exchange_url, json=payload)
    print(f"Exchange endpoint - Status: {response.status_code}, Response: {response.text}")
    print(f"This will likely fail signature verification, but we want to see if it gets past deserialization")
    
    # If the mock signature gives a different error (like 'invalid signature'), 
    # then the format is correct and we're getting past deserialization
    # If it still says 'deserialization', then the format is still wrong somehow


def check_headers_and_format():
    """Try different headers that might be expected"""
    print(f"\n=== Checking Headers and Format Requirements ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Try with different user agents or headers that SDK might use
    headers_to_try = [
        {'Content-Type': 'application/json'},
        {'Content-Type': 'application/json', 'User-Agent': 'hyperliquid-python-sdk'},
        {'Content-Type': 'application/json', 'User-Agent': 'AlgoDrift-Hyperliquid-Client'},
        {'Content-Type': 'application/json', 'Accept': 'application/json'},
    ]
    
    payload = {
        "action": {
            "type": "order",
            "orders": [{
                "a": 0, "b": True, "p": "100", "s": "0.0001", "r": False,
                "t": {"limit": {"tif": "Gtc"}}
            }],
            "grouping": "na"
        },
        "nonce": int(time.time() * 1000),
        "signature": "0x56f912f14d0e472839a20812f48e342a8844a99d03c4a90e23b43c37f48d2a062556c652348849b423489337a934839348393483934839348393483934839348"
    }
    
    url = f"{api.base_url}/exchange"
    
    for i, headers in enumerate(headers_to_try):
        print(f"\n{i+1}. Trying with headers: {headers}")
        try:
            response = requests.post(url, json=payload, headers=headers)
            print(f"   Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            print(f"   Exception: {e}")


if __name__ == "__main__":
    check_testnet_account_status()
    check_headers_and_format()
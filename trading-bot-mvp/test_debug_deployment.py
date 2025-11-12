#!/usr/bin/env python3
"""
Script to test placing actual orders on Hyperliquid testnet with detailed debugging
"""
import time
import json
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config


def debug_place_order():
    """Debug version of place_order to see exact payload"""
    print("=== Debug Order Placement Test ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Prepare order data according to the correct format
    symbol = "BTC/USDC"
    side = "BUY"
    quantity = 0.0001
    price = 104814.27  # from previous test
    order_type = "limit"
    
    # Convert symbol to Hyperliquid format
    coin_symbol = symbol.split('/')[0].upper()

    # Asset mapping
    asset_map = {
        'BTC': 0,
        'ETH': 1,
        'SOL': 2,
        'XRP': 3,
        'BNB': 4,
        'ADA': 5,
        'DOGE': 6,
        'MATIC': 7,
        'TRX': 8,
        'SHIB': 9,
        'DOT': 10,
        'LTC': 11,
        'UNI': 12,
        'LEO': 13,
        'LINK': 14,
        'LUNA': 15,
        'AVAX': 16,
        'ATOM': 17,
        'XMR': 18,
        'ETC': 19,
        'BCH': 20,
        'APE': 21,
        'FIL': 22,
        'APT': 23,
        'NEAR': 24,
        'QNT': 25,
        'MKR': 26,
        'TIA': 27,
        'ICP': 28,
        'IMX': 29,
        'WIF': 30,
        'RENDER': 31,
        'OP': 32,
        'RNDR': 33,
        'PYTH': 34,
        'TNSR': 35,
        'SEI': 36,
        'JTO': 37,
        'BOME': 38,
        'W': 39,
        'NTRN': 40,
        'STRK': 41,
        'SC': 42,
        'TURBO': 43,
        'TAO': 44,
        'FDUSD': 45,
        'JUP': 46,
        'POL': 47,
        'WSTETH': 48,
        'ASTR': 49,
        'FET': 50
    }

    asset_index = asset_map.get(coin_symbol, coin_symbol)

    # Prepare action for signing
    nonce = int(time.time() * 1000)  # Use timestamp as nonce (milliseconds)

    # Create the order according to the correct format from payload.txt
    order_obj = {
        "a": asset_index,               # Asset index (a)
        "b": side.upper() == 'BUY',     # isBuy boolean (b)
        "p": str(price) if price is not None else "0",  # Price as string (p)
        "s": str(quantity),             # Size as string (s)
        "r": False,                     # Reduce only flag (r) - default to False
        "t": (                         # Time in force (t)
            {"limit": {"tif": "Gtc"}}  # Good till canceled for limit orders
            if order_type.lower() == 'limit'
            else {"market": {}}
        )
    }

    # Create the action with correct format from payload.txt
    action = {
        "type": "order",
        "orders": [order_obj],          # Orders array (plural), not single "order" object
        "grouping": "na"                # Normal grouping (na)
    }

    # Sign the action using the correct format
    signature_data = api._sign_action(action, nonce)

    # Prepare the full request payload with signature
    payload = {
        "action": action,
        "nonce": nonce,
        "signature": signature_data["signature"]
    }

    print("DEBUG: Prepared payload:")
    print(json.dumps(payload, indent=2))
    print()

    # Now let's make the actual request
    try:
        import requests
        url = f"{api.base_url}/exchange"
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'AlgoDrift-Hyperliquid-Client'
        }
        
        print(f"Making POST request to: {url}")
        print(f"With headers: {headers}")
        print()
        
        response = requests.post(url, json=payload, headers=headers)
        print(f"Response status: {response.status_code}")
        print(f"Response text: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS! Response JSON:")
            print(json.dumps(result, indent=2))
            return result
        else:
            print(f"❌ ERROR: Status {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ EXCEPTION during request: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_ohlcv_data():
    """Test that OHLCV data fetching still works"""
    print("\n=== Testing OHLCV Data Fetching ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    try:
        df = api.fetch_ohlcv("BTC/USDC", "1m", 5)  # Get 5 minutes of data
        print(f"✅ Successfully fetched {len(df)} OHLCV records:")
        print(df.tail())
    except Exception as e:
        print(f"❌ ERROR fetching OHLCV: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_ohlcv_data()
    print()
    debug_place_order()
#!/usr/bin/env python3
"""
Script to test placing actual orders on Hyperliquid testnet with alternative payload format
"""
import time
import json
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config
from eth_account import Account
from eth_account.messages import encode_defunct


def try_alternative_payload():
    """Try alternative payload format that might include account information"""
    print("=== Testing Alternative Payload Format ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Prepare order data according to the correct format
    symbol = "BTC/USDC"
    side = "BUY"
    quantity = 0.0001
    price = 104814.27
    
    # Convert symbol to Hyperliquid format
    coin_symbol = symbol.split('/')[0].upper()
    asset_map = {
        'BTC': 0, 'ETH': 1, 'SOL': 2, 'XRP': 3, 'BNB': 4, 'ADA': 5,
        'DOGE': 6, 'MATIC': 7, 'TRX': 8, 'SHIB': 9, 'DOT': 10, 'LTC': 11,
        'UNI': 12, 'LEO': 13, 'LINK': 14, 'LUNA': 15, 'AVAX': 16, 'ATOM': 17,
        'XMR': 18, 'ETC': 19, 'BCH': 20, 'APE': 21, 'FIL': 22, 'APT': 23,
        'NEAR': 24, 'QNT': 25, 'MKR': 26, 'TIA': 27, 'ICP': 28, 'IMX': 29,
        'WIF': 30, 'RENDER': 31, 'OP': 32, 'RNDR': 33, 'PYTH': 34, 'TNSR': 35,
        'SEI': 36, 'JTO': 37, 'BOME': 38, 'W': 39, 'NTRN': 40, 'STRK': 41,
        'SC': 42, 'TURBO': 43, 'TAO': 44, 'FDUSD': 45, 'JUP': 46, 'POL': 47,
        'WSTETH': 48, 'ASTR': 49, 'FET': 50
    }
    asset_index = asset_map.get(coin_symbol, coin_symbol)

    nonce = int(time.time() * 1000)

    # Alternative format based on some API documentation that includes account info differently
    # Maybe the account needs to be part of the action or there's different formatting needed
    order_obj = {
        "a": asset_index,
        "b": side.upper() == 'BUY',
        "p": str(price),
        "s": str(quantity),
        "r": False,
        "t": {"limit": {"tif": "Gtc"}}
    }

    # Try the original format again but with a different approach to signing
    action = {
        "type": "order",
        "orders": [order_obj],
        "grouping": "na"
    }

    # The signing method should concatenate the action string with nonce
    action_str = json.dumps(action, separators=(',', ':'), sort_keys=True)
    message_text = action_str + str(nonce)
    message = encode_defunct(text=message_text)
    signed_message = Account.sign_message(message, api.private_key)

    # Try ORIGINAL format first (like in payload.txt example)
    original_payload = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex()
    }

    print("TRYING ORIGINAL PAYLOAD FORMAT:")
    print(json.dumps(original_payload, indent=2))
    print()

    # Make the request
    import requests
    url = f"{api.base_url}/exchange"
    headers = {'Content-Type': 'application/json'}
    
    response = requests.post(url, json=original_payload, headers=headers)
    print(f"Original format - Status: {response.status_code}, Response: {response.text}")
    
    if response.status_code == 200:
        print("✅ Original format worked!")
        return response.json()
    
    # If original didn't work, try with Account object at top level like in the old format maybe
    # BUT according to payload.txt, we should NOT include account at top level
    print("\nThe deserialization error continues to suggest the format is still wrong.")
    print("Let me check if there's an issue with the asset index or other fields...")
    
    # Let's try using the asset name instead of index, in case the testnet is different
    order_obj_with_name = {
        "a": coin_symbol,  # Try using name instead of index
        "b": side.upper() == 'BUY',
        "p": str(price),
        "s": str(quantity),
        "r": False,
        "t": {"limit": {"tif": "Gtc"}}
    }

    action_with_name = {
        "type": "order",
        "orders": [order_obj_with_name],
        "grouping": "na"
    }

    action_str = json.dumps(action_with_name, separators=(',', ':'), sort_keys=True)
    message_text = action_str + str(nonce)
    message = encode_defunct(text=message_text)
    signed_message = Account.sign_message(message, api.private_key)

    name_payload = {
        "action": action_with_name,
        "nonce": nonce,
        "signature": signed_message.signature.hex()
    }

    print("\nTRYING WITH ASSET NAME FORMAT:")
    print(json.dumps(name_payload, indent=2))
    print()

    response2 = requests.post(url, json=name_payload, headers=headers)
    print(f"Asset name format - Status: {response2.status_code}, Response: {response2.text}")
    
    if response2.status_code == 200:
        print("✅ Asset name format worked!")
        return response2.json()
    
    print("\nStill getting deserialization error. Let me look at other possible issues...")
    
    # The issue might be with the request headers or the API endpoint
    print(f"Base URL: {api.base_url}")
    print(f"Testing with headers: {headers}")
    
    # Try with a different content-type approach
    import requests
    response3 = requests.post(
        url, 
        data=json.dumps(original_payload), 
        headers={'Content-Type': 'application/json'}
    )
    print(f"With explicit data param - Status: {response3.status_code}, Response: {response3.text}")
    
    return None


def test_simple_info_call():
    """Test a simpler info call to make sure basic connectivity works"""
    print("\n=== Testing Simple Info Call ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Test simplest possible call - fetch all mid prices
    try:
        import requests
        url = f"{api.base_url}/info"
        payload = {"type": "allMids"}
        headers = {'Content-Type': 'application/json'}
        
        print(f"Making call to: {url}")
        print(f"Payload: {payload}")
        
        response = requests.post(url, json=payload, headers=headers)
        print(f"Info call - Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Info call successful. Response keys: {list(result.keys())[:5]}")  # Show first 5 keys
            return True
        else:
            print(f"❌ Info call failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception in info call: {e}")
        return False


if __name__ == "__main__":
    print("Testing Hyperliquid connection...")
    
    # First test basic connectivity
    basic_works = test_simple_info_call()
    
    if basic_works:
        print("\nBasic connectivity works. Now testing order placement...")
        result = try_alternative_payload()
    else:
        print("\nBasic connectivity failed. The issue may be with API keys or endpoint.")
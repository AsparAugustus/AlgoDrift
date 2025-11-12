#!/usr/bin/env python3
"""
Test different request encoding methods
"""
import time
import json
import requests
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config
from eth_account import Account
from eth_account.messages import encode_defunct


def test_different_encodings():
    """Test different ways of encoding the request"""
    print("=== Testing Different Request Encodings ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Prepare the correct payload structure
    asset_index = 0  # BTC
    is_buy = True
    limit_price = "104814.27"
    sz = "0.0001"
    reduce_only = False
    tif = "Gtc"
    
    nonce = int(time.time() * 1000)
    
    action = {
        "type": "order",
        "orders": [{
            "a": asset_index,
            "b": is_buy,
            "p": limit_price,
            "s": sz,
            "r": reduce_only,
            "t": {"limit": {"tif": tif}}
        }],
        "grouping": "na"
    }
    
    # Sign the action
    action_str = json.dumps(action, separators=(',', ':'), sort_keys=True)
    message_text = action_str + str(nonce)
    message = encode_defunct(text=message_text)
    signed_message = Account.sign_message(message, api.private_key)

    payload = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex()
    }
    
    url = f"{api.base_url}/exchange"
    
    print(f"URL: {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print()
    
    # Test 1: Standard json parameter
    print("1. Testing with requests.post(url, json=payload)...")
    response1 = requests.post(url, json=payload, headers={'Content-Type': 'application/json'})
    print(f"   Status: {response1.status_code}, Response: {response1.text}")
    
    # Test 2: Manual JSON string with proper content-type
    print("\n2. Testing with requests.post(url, data=json_string)...")
    json_string = json.dumps(payload)
    response2 = requests.post(url, data=json_string, headers={'Content-Type': 'application/json'})
    print(f"   Status: {response2.status_code}, Response: {response2.text}")
    
    # Test 3: Using bytes
    print("\n3. Testing with requests.post(url, data=bytes)...")
    json_bytes = json_string.encode('utf-8')
    response3 = requests.post(url, data=json_bytes, headers={'Content-Type': 'application/json'})
    print(f"   Status: {response3.status_code}, Response: {response3.text}")
    
    # Test 4: Different content-type header
    print("\n4. Testing with application/json content-type without charset...")
    response4 = requests.post(url, json=payload)
    print(f"   Status: {response4.status_code}, Response: {response4.text}")
    
    # Test 5: Check if there are any non-ASCII characters or encoding issues
    print("\n5. Testing if payload has encoding issues...")
    try:
        json_check = json.dumps(payload)
        print(f"   JSON serialization successful, length: {len(json_check)}")
        print(f"   Contains non-ASCII: {not all(ord(c) < 128 for c in json_check)}")
    except Exception as e:
        print(f"   JSON serialization failed: {e}")
    
    # Test 6: Maybe testnet requires different endpoint or there's a different issue
    print("\n6. Testing other API endpoint to make sure connectivity is OK...")
    info_url = f"{api.base_url}/info"
    info_payload = {"type": "allMids"}
    info_response = requests.post(info_url, json=info_payload)
    print(f"   Info endpoint - Status: {info_response.status_code}")
    if info_response.status_code == 200:
        print("   Info endpoint working - so basic connectivity is OK")
    else:
        print(f"   Info endpoint also failed: {info_response.text}")


def test_minimum_valid_payload():
    """Test with minimal payload to see at what point it fails"""
    print("\n=== Testing Minimum Valid Payload ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Try a minimal action payload
    basic_payload = {
        "action": {"type": "ping"},  # Minimal action
        "nonce": int(time.time() * 1000),
        "signature": "0x56f912f14d0e472839a20812f48e342a8844a99d03c4a90e23b43c37f48d2a062556c652348849b423489337a934839348393483934839348393483934839348"
    }
    
    url = f"{api.base_url}/exchange"
    response = requests.post(url, json=basic_payload)
    print(f"Basic payload - Status: {response.status_code}, Response: {response.text}")
    
    # Try a valid action type but minimal content
    order_payload = {
        "action": {"type": "order", "orders": [], "grouping": "na"},
        "nonce": int(time.time() * 1000),
        "signature": "0x56f912f14d0e472839a20812f48e342a8844a99d03c4a90e23b43c37f48d2a062556c652348849b423489337a934839348393483934839348393483934839348"
    }
    
    response2 = requests.post(url, json=order_payload)
    print(f"Empty orders payload - Status: {response2.status_code}, Response: {response2.text}")


if __name__ == "__main__":
    test_different_encodings()
    test_minimum_valid_payload()
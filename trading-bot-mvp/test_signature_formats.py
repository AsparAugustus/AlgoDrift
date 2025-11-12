#!/usr/bin/env python3
"""
Test with signature as object instead of hex string
"""
import time
import json
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config
from eth_account import Account
from eth_account.messages import encode_defunct


def test_signature_as_object():
    """Test if signature needs to be an object rather than hex string"""
    print("=== Testing Signature as Object ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Prepare order details
    asset_index = 0  # BTC
    is_buy = True
    limit_price = "104814.27"
    sz = "0.0001"  # size as string
    reduce_only = False
    tif = "Gtc"  # good till canceled
    
    nonce = int(time.time() * 1000)
    
    # Create the action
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
    
    # Try signature as hex string (current way)
    payload_hex = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex()  # hex string
    }

    # Try signature as object (maybe this is it)
    payload_obj = {
        "action": action,
        "nonce": nonce,
        "signature": {
            "signature": signed_message.signature.hex(),
            "key": api.account_address  # maybe key is needed?
        }
    }
    
    import requests
    url = f"{api.base_url}/exchange"
    headers = {'Content-Type': 'application/json'}
    
    print("Testing with signature as hex string...")
    response1 = requests.post(url, json=payload_hex, headers=headers)
    print(f"Hex string - Status: {response1.status_code}, Response: {response1.text}")
    
    print("\nTesting with signature as object...")
    response2 = requests.post(url, json=payload_obj, headers=headers)
    print(f"Object format - Status: {response2.status_code}, Response: {response2.text}")

    # Another possibility: Maybe signature is in a different format
    # Based on some examples, maybe it's just the r, s, v components
    raw_signature = signed_message.signature
    r = raw_signature[:32].hex()
    s = raw_signature[32:64].hex()
    v = raw_signature[64:].hex()
    
    payload_rsv = {
        "action": action,
        "nonce": nonce,
        "signature": {
            "r": r,
            "s": s,
            "v": v
        }
    }
    
    print("\nTesting with r,s,v signature format...")
    response3 = requests.post(url, json=payload_rsv, headers=headers)
    print(f"RSV format - Status: {response3.status_code}, Response: {response3.text}")
    
    # The most likely format is still hex string based on the API documentation.
    # Let me check if there's an issue with the signing process itself
    print(f"\nDebugging the signing process:")
    print(f"Action string: {action_str}")
    print(f"Message text: {message_text}")
    print(f"Message hash: {message}")
    print(f"Signed signature: {signed_message.signature.hex()}")


def test_exact_payload_from_docs():
    """Try the exact payload format from payload.txt"""
    print("\n=== Testing Exact Payload from Docs ===")
    
    # Use the exact format from payload.txt
    payload = {
        "action": {
            "type": "order",
            "orders": [
                {
                    "a": 0,  # BTC asset index
                    "b": True,  # buy
                    "p": "100",  # price as string
                    "s": "0.0001",  # size as string
                    "r": False,
                    "t": { "limit": { "tif": "Gtc" } }
                }
            ],
            "grouping": "na"
        },
        "nonce": 1699999999999,  # Fixed timestamp for testing consistency
        "signature": "0x56f912f14d0e472839a20812f48e342a8844a99d03c4a90e23b43c37f48d2a062556c652348849b423489337a934839348393483934839348393483934839348"  # Mock signature
    }
    
    print("Testing with exact format from docs (with mock signature)...")
    import requests
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    url = f"{api.base_url}/exchange"
    headers = {'Content-Type': 'application/json'}
    
    response = requests.post(url, json=payload, headers=headers)
    print(f"Exact format - Status: {response.status_code}, Response: {response.text}")
    
    # This will likely fail due to invalid signature, but if the format is correct
    # we might get a different error message (like signature verification failed)
    # instead of deserialization error


if __name__ == "__main__":
    test_signature_as_object()
    test_exact_payload_from_docs()
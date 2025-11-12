#!/usr/bin/env python3
"""
Script to try the proper Hyperliquid SDK format based on common examples
"""
import time
import json
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config
from eth_account import Account
from eth_account.messages import encode_defunct


def try_sdk_format():
    """Try the format that matches Hyperliquid Python SDK"""
    print("=== Trying SDK-Compatible Format ===")
    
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
    
    # Create the action according to SDK format (from examples)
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
    
    # Sign the action - this is correct
    action_str = json.dumps(action, separators=(',', ':'), sort_keys=True)
    message_text = action_str + str(nonce)
    message = encode_defunct(text=message_text)
    signed_message = Account.sign_message(message, api.private_key)

    # Based on SDK examples, the payload might need to include account info at the top level
    # Let's try this format based on SDK examples:
    payload_with_account = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex(),
        "account": {
            "owner": api.account_address,
            "number": 0
        }
    }

    print("TRYING PAYLOAD WITH ACCOUNT INFO:")
    print(json.dumps(payload_with_account, indent=2))
    print()

    # Make request
    import requests
    url = f"{api.base_url}/exchange"
    headers = {'Content-Type': 'application/json'}
    
    response = requests.post(url, json=payload_with_account, headers=headers)
    print(f"With account info - Status: {response.status_code}, Response: {response.text}")
    
    if response.status_code == 200:
        print("✅ Payload with account worked!")
        return response.json()
    
    # Try without account info again to confirm
    original_payload = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex()
    }
    
    print("\nTRYING ORIGINAL PAYLOAD AGAIN:")
    print(json.dumps(original_payload, indent=2))
    print()
    
    response2 = requests.post(url, json=original_payload, headers=headers)
    print(f"Original format - Status: {response2.status_code}, Response: {response2.text}")
    
    # One more possibility: maybe the testnet has special requirements
    # or maybe there's a different format for the account field name
    # Let's also try with the account field but different casing
    payload_with_caps_account = {
        "Action": action,  # Different capitalization
        "Nonce": nonce,
        "Signature": signed_message.signature.hex(),
        "Account": {
            "owner": api.account_address,
            "number": 0
        }
    }
    
    print("\nTRYING WITH CAMEL CASED FIELDS:")
    print(json.dumps(payload_with_caps_account, indent=2))
    print()
    
    response3 = requests.post(url, json=payload_with_caps_account, headers=headers)
    print(f"Camel case format - Status: {response3.status_code}, Response: {response3.text}")
    
    return None


def test_with_minimal_order():
    """Try with a minimal order to see if it's a size/amount issue"""
    print("\n=== Testing with Minimal Order ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    nonce = int(time.time() * 1000)
    
    # Try with a very basic order to see if structure is the issue
    action = {
        "type": "order",
        "orders": [{
            "a": 0,  # BTC
            "b": True,  # buy
            "p": "100",  # price
            "s": "0.0001",  # size
            "r": False,  # reduce only
            "t": {"limit": {"tif": "Gtc"}}
        }],
        "grouping": "na"
    }
    
    action_str = json.dumps(action, separators=(',', ':'), sort_keys=True)
    message_text = action_str + str(nonce)
    message = encode_defunct(text=message_text)
    signed_message = Account.sign_message(message, api.private_key)

    # Try both formats
    payload1 = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex()
    }
    
    # And with account
    payload2 = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex(),
        "account": {
            "owner": api.account_address,
            "number": 0
        }
    }
    
    import requests
    url = f"{api.base_url}/exchange"
    headers = {'Content-Type': 'application/json'}
    
    print("Testing minimal order without account...")
    response1 = requests.post(url, json=payload1, headers=headers)
    print(f"Without account - Status: {response1.status_code}, Response: {response1.text}")
    
    print("\nTesting minimal order with account...")
    response2 = requests.post(url, json=payload2, headers=headers)
    print(f"With account - Status: {response2.status_code}, Response: {response2.text}")


if __name__ == "__main__":
    print("Testing different payload formats...")
    
    try_sdk_format()
    test_with_minimal_order()
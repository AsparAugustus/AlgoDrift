#!/usr/bin/env python3
"""
Try signature as object format
"""
import time
import json
from eth_account import Account
from eth_account.messages import encode_defunct


def test_signature_object_format():
    """Test if signature should be an object, not hex string"""
    print("=== Testing Signature as Object Format ===")
    
    # Test private key (using testnet key)
    private_key = "0xf93d6f481716b4afb06b36be5cf80bdad2d48656dc7e0aa8c74a0eb455ec724c"
    account_address = "0x7F847c733820Bdb17fcd5c35DF65eD96AFCa6ebe"
    
    # Create the action
    action = {
        "type": "order",
        "orders": [{
            "a": 0,      # asset index (BTC)
            "b": True,   # buy
            "p": "100",  # price as string
            "s": "0.0001",  # size as string
            "r": False,  # reduce only
            "t": {"limit": {"tif": "Gtc"}}  # time in force
        }],
        "grouping": "na"
    }
    
    nonce = int(time.time() * 1000)
    
    # Sign the action
    action_str = json.dumps(action, separators=(',', ':'), sort_keys=True)
    message_text = action_str + str(nonce)
    message = encode_defunct(text=message_text)
    signed_message = Account.sign_message(message, private_key)

    print(f"Action string: {action_str}")
    print(f"Message text: {message_text}")
    print(f"Signature: {signed_message.signature.hex()}")
    
    # Try 1: Signature as hex string (current implementation)
    payload_hex = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex()
    }
    
    # Try 2: Signature as object with signature field (maybe this is what SDK generates)
    payload_obj = {
        "action": action,
        "nonce": nonce,
        "signature": {
            "signature": signed_message.signature.hex(),
            "key": account_address  # Maybe key is required
        }
    }
    
    # Try 3: Based on EIP-712 patterns
    payload_eip712 = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex(),
        "account": {
            "owner": account_address,
            "number": 0
        }
    }
    
    import requests
    
    base_url = "https://api.hyperliquid-testnet.xyz"
    url = f"{base_url}/exchange"
    
    for i, (name, payload) in enumerate([
        ("Hex string signature", payload_hex),
        ("Object signature", payload_obj),
        ("With account", payload_eip712)
    ], 1):
        print(f"\n{i}. Testing {name}:")
        print(json.dumps(payload, indent=2))
        
        try:
            response = requests.post(url, json=payload, headers={'Content-Type': 'application/json'})
            print(f"   Status: {response.status_code}, Response: {response.text[:100]}")
            
            if "Failed to deserialize" not in response.text:
                print("   🎉 THIS FORMAT DIDN'T FAIL WITH DESERIALIZATION ERROR!")
                print("   This is progress - it's getting past the JSON parsing stage")
        except Exception as e:
            print(f"   Error: {e}")


def check_sdk_source():
    """Check if there's documentation about the exact format from SDK"""
    print("\n=== Looking for Additional Format Clues ===")
    
    # From various Hyperliquid examples, sometimes they include account in the action
    # Let me try a format where account info is in the action for authentication
    private_key = "0xf93d6f481716b4afb06b36be5cf80bdad2d48656dc7e0aa8c74a0eb455ec724c"
    account_address = "0x7F847c733820Bdb17fcd5c35DF65eD96AFCa6ebe"
    
    # Maybe the account info goes inside the action for authentication
    action_with_auth = {
        "type": "order",
        "orders": [{
            "a": 0, "b": True, "p": "100", "s": "0.0001", "r": False,
            "t": {"limit": {"tif": "Gtc"}}
        }],
        "grouping": "na",
        "account": account_address  # Maybe account goes here?
    }
    
    # Sign it
    nonce = int(time.time() * 1000)
    action_str = json.dumps(action_with_auth, separators=(',', ':'), sort_keys=True)
    message_text = action_str + str(nonce)
    message = encode_defunct(text=message_text)
    signed_message = Account.sign_message(message, private_key)
    
    payload = {
        "action": action_with_auth,  # Action now includes account
        "nonce": nonce,
        "signature": signed_message.signature.hex()
    }
    
    print("Testing with account in action:")
    print(json.dumps(payload, indent=2))
    
    import requests
    url = "https://api.hyperliquid-testnet.xyz/exchange"
    response = requests.post(url, json=payload)
    print(f"Status: {response.status_code}, Response: {response.text}")


if __name__ == "__main__":
    test_signature_object_format()
    check_sdk_source()
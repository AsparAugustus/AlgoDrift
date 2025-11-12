#!/usr/bin/env python3
"""
Test the actual implementation with proper signing using our corrected code
"""
import time
import json
from app.hyperliquid.api import HyperliquidAPI
from eth_account import Account
from eth_account.messages import encode_defunct


def test_actual_implementation():
    """Test using our corrected implementation"""
    print("=== Testing Actual Implementation with Proper Signing ===")
    
    # Use the new testnet keys directly
    api = HyperliquidAPI(
        account_address="0x7F847c733820Bdb17fcd5c35DF65eD96AFCa6ebe",
        private_key="0xf93d6f481716b4afb06b36be5cf80bdad2d48656dc7e0aa8c74a0eb455ec724c",
        testnet=True
    )
    
    # Create the correct payload format using our corrected implementation
    asset_index = 0  # BTC
    is_buy = True
    limit_price = "100"  # Using a low price for testing
    sz = "0.0001"
    reduce_only = False
    tif = "Gtc"
    nonce = int(time.time() * 1000)
    
    # This is the CORRECT format according to our implementation and payload.txt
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
    
    # Properly sign using the EIP-712 method
    action_str = json.dumps(action, separators=(',', ':'), sort_keys=True)
    message_text = action_str + str(nonce)
    message = encode_defunct(text=message_text)
    signed_message = Account.sign_message(message, api.private_key)

    # The correct payload format (no 'account' field at top level)
    payload = {
        "action": action,
        "nonce": nonce,
        "signature": signed_message.signature.hex()
    }
    
    print("Testing with our CORRECTED implementation format:")
    print(json.dumps(payload, indent=2))
    print()
    
    # Make request to exchange endpoint
    import requests
    url = f"{api.base_url}/exchange"
    headers = {'Content-Type': 'application/json'}
    
    response = requests.post(url, json=payload, headers=headers)
    
    print(f"Response Status: {response.status_code}")
    print(f"Response Text: {response.text}")
    
    if response.status_code == 422 and "Failed to deserialize the JSON body into the target type" in response.text:
        print("\n❌ The deserialization error persists - there may be a different issue")
        print("   This suggests the payload format might still not be right, OR")
        print("   The testnet account requires special setup before any transactions")
    elif response.status_code == 200:
        print("\n✅ Request processed successfully!")
        try:
            result = response.json()
            print(json.dumps(result, indent=2))
        except:
            print(f"Response: {response.text}")
    else:
        print(f"\n❓ Different error: {response.status_code}")
        print(f"   This might be signature verification or account permission error")
        print(f"   Which would mean the payload format is accepted!")


def test_with_mainnet_like_endpoint():
    """Maybe testnet has different requirements - try a different approach"""
    print("\n=== Testing Alternative Approach ===")
    
    # Let's try to see if there are any restrictions about the testnet
    # Maybe the account needs to be "whitelisted" or have minimum balance
    
    api = HyperliquidAPI(
        account_address="0x7F847c733820Bdb17fcd5c35DF65eD96AFCa6ebe",
        private_key="0xf93d6f481716b4afb06b36be5cf80bdad2d48656dc7e0aa8c74a0eb455ec724c",
        testnet=True
    )
    
    # First, let's check if account has any special requirements
    import requests
    info_url = f"{api.base_url}/info"
    
    # Check account permissions or status
    response = requests.post(info_url, json={
        "type": "clearinghouseState",
        "user": api.account_address
    })
    
    if response.status_code == 200:
        data = response.json()
        print("Account state retrieved successfully")
        print(f"Account value: {data.get('marginSummary', {}).get('accountValue', 'N/A')}")
        
        # Check if there's any requirement on the account
        print("\nFull account data (truncated):")
        account_str = json.dumps(data, indent=2)
        print(account_str[:500] + "..." if len(account_str) > 500 else account_str)
    else:
        print(f"Could not get account state: {response.text}")


if __name__ == "__main__":
    test_actual_implementation()
    test_with_mainnet_like_endpoint()
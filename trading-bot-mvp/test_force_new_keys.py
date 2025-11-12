#!/usr/bin/env python3
"""
Force testnet mode with updated keys
"""
import time
import json
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config


def force_testnet_with_new_keys():
    """Force using testnet with the new keys"""
    print("=== Force Testnet Mode with New Keys ===")
    
    # Use the new testnet keys directly
    api = HyperliquidAPI(
        account_address="0x7F847c733820Bdb17fcd5c35DF65eD96AFCa6ebe",
        private_key="0xf93d6f481716b4afb06b36be5cf80bdad2d48656dc7e0aa8c74a0eb455ec724c",
        testnet=True  # Force testnet
    )
    
    print(f"Account: {api.account_address}")
    print(f"Testnet mode: {api.testnet}")
    
    try:
        # Get balance
        print("\n1. Checking account balance...")
        balance = api.get_balance()
        print(f"   Balance: {balance}")
        
        if float(balance['total_collateral']) > 0:
            print("   ✅ Account has funds!")
            
            # Get price
            print("\n2. Getting current price...")
            price = api.fetch_price("BTC/USDC")
            print(f"   BTC/USDC: ${price}")
            
            # Try to place an order
            print("\n3. Attempting to place order...")
            try:
                result = api.place_order(
                    symbol="BTC/USDC",
                    side="BUY",
                    quantity=0.0001,
                    order_type="limit", 
                    price=price * 0.99
                )
                print(f"   ✅ SUCCESS! Result: {json.dumps(result, indent=2)}")
            except Exception as e:
                print(f"   ❌ Error placing order: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("   ❌ No funds in account")
            
            # Let's try to get more detailed info about the account
            print("\n4. Getting detailed account info...")
            import requests
            info_url = f"{api.base_url}/info"
            
            # Try to get user-specific info
            user_info_payload = {
                "type": "clearinghouseState",
                "user": api.account_address
            }
            
            response = requests.post(info_url, json=user_info_payload)
            if response.status_code == 200:
                user_data = response.json()
                print(f"   Full user data: {json.dumps(user_data, indent=2)[:500]}...")  # First 500 chars
            else:
                print(f"   Could not get user data: {response.text}")
                
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


def try_exchange_with_funded_account():
    """Try to make exchange call to see if it's working now"""
    print("\n=== Testing Exchange Endpoint ===")
    
    api = HyperliquidAPI(
        account_address="0x7F847c733820Bdb17fcd5c35DF65eD96AFCa6ebe",
        private_key="0xf93d6f481716b4afb06b36be5cf80bdad2d48656dc7e0aa8c74a0eb455ec724c",
        testnet=True
    )
    
    # Try to make a simple call to the exchange endpoint
    import requests
    
    # Create a simple action (doesn't matter if valid, we want to test if endpoint responds)
    payload = {
        "action": {
            "type": "ping"  # This type might not exist, but will test if it gets past deserialization
        },
        "nonce": int(time.time() * 1000),
        "signature": "0x56f912f14d0e472839a20812f48e342a8844a99d03c4a90e23b43c37f48d2a062556c652348849b423489337a934839348393483934839348393483934839348"
    }
    
    url = f"{api.base_url}/exchange"
    response = requests.post(url, json=payload)
    print(f"Exchange with fake signature - Status: {response.status_code}, Response: {response.text}")
    
    # If this still gives "Failed to deserialize", then the account isn't the issue


if __name__ == "__main__":
    force_testnet_with_new_keys()
    try_exchange_with_funded_account()
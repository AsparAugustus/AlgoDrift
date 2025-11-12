#!/usr/bin/env python3
"""
Test using the actual API methods to see if our implementation is right
"""
import time
import json
from app.hyperliquid.api import HyperliquidAPI
from unittest.mock import patch


def test_api_methods():
    """Test using the actual API methods after our changes"""
    print("=== Testing with Actual API Methods (Our Updated Implementation) ===")
    
    # Initialize with the new testnet keys
    api = HyperliquidAPI(
        account_address="0x7F847c733820Bdb17fcd5c35DF65eD96AFCa6ebe",
        private_key="0xf93d6f481716b4afb06b36be5cf80bdad2d48656dc7e0aa8c74a0eb455ec724c",
        testnet=True
    )
    
    # Test 1: Info methods should work
    print("1. Testing info methods (should work)...")
    try:
        price = api.fetch_price("BTC/USDC")
        print(f"   ✅ fetch_price: ${price}")
    except Exception as e:
        print(f"   ❌ fetch_price failed: {e}")
    
    try:
        balance = api.get_balance()
        print(f"   ✅ get_balance: {balance['total_collateral']}")
    except Exception as e:
        print(f"   ❌ get_balance failed: {e}")
    
    # Test 2: Now let's see what our place_order method generates
    print("\n2. Testing place_order with mocking to see generated payload...")
    
    # Mock the _make_request method to capture what gets sent, without actually sending
    with patch.object(api, '_make_request') as mock_request:
        mock_request.return_value = {"status": "mocked_success"}
        
        try:
            result = api.place_order(
                symbol="BTC/USDC",
                side="BUY",
                quantity=0.0001,
                order_type="limit",
                price=100.0
            )
            
            print(f"   place_order called _make_request")
            print(f"   Args passed to _make_request: {mock_request.call_args}")
            
            # Extract the payload that would be sent
            call_args = mock_request.call_args
            if call_args:
                method, endpoint, payload = call_args[0]
                print(f"   Method: {method}")
                print(f"   Endpoint: {endpoint}")
                print(f"   Payload sent (from our updated implementation):")
                print(json.dumps(payload, indent=2))
                
        except Exception as e:
            print(f"   ❌ place_order failed: {e}")
            import traceback
            traceback.print_exc()

    # Test 3: Let's also check what cancel_order generates
    print("\n3. Testing cancel_order with mocking...")
    with patch.object(api, '_make_request') as mock_request:
        mock_request.return_value = {"status": "mocked_success"}
        
        try:
            result = api.cancel_order("12345", "BTC/USDC")
            
            call_args = mock_request.call_args
            if call_args:
                method, endpoint, payload = call_args[0]
                print(f"   cancel_order payload (from our updated implementation):")
                print(json.dumps(payload, indent=2))
                
        except Exception as e:
            print(f"   ❌ cancel_order failed: {e}")
            import traceback
            traceback.print_exc()


def compare_with_working_info():
    """Compare the exchange endpoint request with working info endpoint"""
    print("\n=== Comparing Exchange vs Info Requests ===")
    
    api = HyperliquidAPI(
        account_address="0x7F847c733820Bdb17fcd5c35DF65eD96AFCa6ebe",
        private_key="0xf93d6f481716b4afb06b36be5cf80bdad2d48656dc7e0aa8c74a0eb455ec724c",
        testnet=True
    )
    
    import requests
    
    # This works (info endpoint)
    print("Info endpoint request (works):")
    info_payload = {"type": "allMids"}
    info_resp = requests.post(f"{api.base_url}/info", json=info_payload)
    print(f"  Status: {info_resp.status_code} (should be 200)")
    
    # This doesn't work (exchange endpoint with our payload)
    print("\nExchange endpoint with our payload (doesn't work):")
    test_payload = {
        "action": {"type": "ping"},  # Minimal valid-looking action
        "nonce": int(time.time() * 1000),
        "signature": "0x56f912f14d0e472839a20812f48e342a8844a99d03c4a90e23b43c37f48d2a062556c652348849b423489337a934839348393483934839348393483934839348"
    }
    exchange_resp = requests.post(f"{api.base_url}/exchange", json=test_payload)
    print(f"  Status: {exchange_resp.status_code} (should NOT be 422 deserialization)")
    print(f"  Response: {exchange_resp.text}")
    
    print(f"\nThis suggests there might be an issue with the exchange endpoint on testnet")
    print(f"OR there's a server-side configuration that rejects all exchange calls")
    print(f"OR there's a specific format requirement we're missing")


if __name__ == "__main__":
    test_api_methods()
    compare_with_working_info()
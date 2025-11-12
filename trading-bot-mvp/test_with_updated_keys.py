#!/usr/bin/env python3
"""
Test placing actual orders on Hyperliquid testnet with updated keys
"""
import time
import json
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config


def test_with_updated_keys():
    """Test with the new updated testnet keys"""
    print("=== Testing with Updated Testnet Keys ===")
    
    print(f"Testnet account: {Config.HYPE_TESTNET_ACCOUNT_ADDRESS}")
    print(f"Config testnet mode: {Config.TESTNET_MODE}")
    
    # Initialize API with updated keys
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    try:
        # Check balance first
        print("\n1. Checking account balance...")
        balance = api.get_balance()
        print(f"   Balance info:")
        print(f"     Total Collateral: {balance['total_collateral']}")
        print(f"     Free Collateral: {balance['free_collateral']}")
        print(f"     Margin Used: {balance['margin_used']}")
        print(f"     Number of Positions: {len(balance['positions'])}")
        
        if float(balance['total_collateral']) <= 0:
            print("   ⚠️  Account still has zero balance")
        else:
            print("   ✅ Account has funds!")
            
        # Check if we can fetch a price
        print("\n2. Testing price fetch...")
        try:
            price = api.fetch_price("BTC/USDC")
            print(f"   BTC/USDC price: ${price}")
        except Exception as e:
            print(f"   Error fetching price: {e}")
            
        # Try to place a minimal order
        print("\n3. Attempting to place a minimal order...")
        if float(balance['total_collateral']) > 0:
            try:
                result = api.place_order(
                    symbol="BTC/USDC",
                    side="BUY", 
                    quantity=0.0001,  # Very small quantity
                    order_type="limit",
                    price=price * 0.95  # Slightly below market price
                )
                print(f"   ✅ SUCCESS! Order result:")
                print(json.dumps(result, indent=2))
            except Exception as e:
                print(f"   ❌ Error placing order: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("   💰 Account has no funds, cannot place orders")
            
    except Exception as e:
        print(f"❌ Overall error: {e}")
        import traceback
        traceback.print_exc()


def test_info_endpoints():
    """Test various info endpoints to see account status"""
    print("\n=== Testing Info Endpoints ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    endpoints_to_try = [
        ("clearinghouseState", {"type": "clearinghouseState", "user": api.account_address}),
        ("openOrders", {"type": "openOrders", "user": api.account_address, "coin": "BTC"}),
        ("userFills", {"type": "userFills", "user": api.account_address}),
        ("metaAndAssetCtxs", {"type": "metaAndAssetCtxs"}),
    ]
    
    import requests
    
    for name, payload in endpoints_to_try:
        try:
            response = requests.post(f"{api.base_url}/info", json=payload)
            print(f"   {name}: Status {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                if name == "clearinghouseState":
                    print(f"     Account Value: {data.get('marginSummary', {}).get('accountValue', 'Unknown')}")
        except Exception as e:
            print(f"   {name}: Error - {e}")


if __name__ == "__main__":
    test_info_endpoints()
    test_with_updated_keys()
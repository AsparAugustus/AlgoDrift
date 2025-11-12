#!/usr/bin/env python3
"""
Script to test placing actual orders on Hyperliquid testnet
"""
import time
import json
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config


def test_hyperliquid_testnet_order():
    """Test placing an actual order on Hyperliquid testnet"""
    print("=== Testing Hyperliquid Testnet Order Placement ===\n")
    
    # Initialize API with testnet credentials
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    print(f"Account address: {api.account_address}")
    print(f"Using testnet: {api.testnet}")
    print()
    
    try:
        # First, check the current price to determine a reasonable order price
        print("Fetching current BTC price...")
        current_price = api.fetch_price("BTC/USDC")
        print(f"Current BTC price: ${current_price}")
        
        # Calculate a very small order size to stay within testnet balance
        # Assuming a $20 balance and wanting to risk about $5 or less
        # Let's use a very small amount like 0.0001 BTC
        quantity = 0.0001
        order_price = current_price * 0.99  # Slightly below market price for a buy order
        
        print(f"\nAttempting to place BUY order for {quantity} BTC at ${order_price}")
        
        # Place a small test order
        result = api.place_order(
            symbol="BTC/USDC",
            side="BUY",
            quantity=quantity,
            order_type="limit",
            price=order_price
        )
        
        print(f"\n✅ SUCCESS! Order placed:")
        print(json.dumps(result, indent=2))
        
        # Also try fetching positions to see the order/result
        print("\nFetching positions...")
        positions = api.get_positions()
        print(f"Positions: {positions}")
        
        # Get open orders
        print("\nFetching open orders...")
        open_orders = api.get_open_orders("BTC/USDC")
        print(f"Open BTC/USDC orders: {len(open_orders)}")
        for order in open_orders:
            print(f"  - Order ID: {order['order_id']}, Side: {order['side']}, Price: {order['limit_px']}, Qty: {order['sz']}")
        
    except Exception as e:
        print(f"\n❌ ERROR placing order: {e}")
        import traceback
        traceback.print_exc()
        
        # If order placement failed, let's try just fetching some data to make sure basic connectivity works
        try:
            print("\nTrying to fetch basic data to verify API connectivity...")
            balance = api.get_balance()
            print(f"Balance retrieved: {balance}")
        except Exception as e2:
            print(f"❌ Also failed to fetch balance: {e2}")


def test_cancel_order():
    """Test cancelling an order - but only if we have open orders"""
    print("\n=== Testing Cancel Order ===")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # First get open orders
    try:
        open_orders = api.get_open_orders("BTC/USDC")
        if open_orders:
            order_id = open_orders[0]['order_id']
            print(f"Attempting to cancel order ID: {order_id}")
            
            result = api.cancel_order(order_id, "BTC/USDC")
            print(f"✅ Cancel response: {result}")
        else:
            print("No open orders to cancel")
    except Exception as e:
        print(f"❌ ERROR cancelling order: {e}")
        import traceback
        traceback.print_exc()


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
    print("Testing Hyperliquid API with corrected payload format...\n")
    
    # Test basic functionality first
    test_ohlcv_data()
    
    # Then test order placement
    test_hyperliquid_testnet_order()
    
    # Then test order cancellation if needed
    test_cancel_order()
    
    print("\n=== Test Complete ===")
"""
Test based on the correct payload format from payload.txt
"""
import json
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config
import time

def test_correct_payload_format():
    """Test the correct payload format based on the provided payload.txt"""
    print("=== TESTING CORRECT PAYLOAD FORMAT ===\n")
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Read the correct format from payload.txt
    print("Creating the correct format based on payload.txt...")
    
    # Prepare order data according to the correct format
    # From payload.txt: 
    # a = asset (index), b = isBuy, p = price, s = size, r = reduceOnly, t = time-in-force
    # Orders go in an array under 'orders' field
    # Asset mapping: BTC = 0, ETH = 1, etc. (based on common index mapping)
    
    # For BTC/USDC, asset index is typically 0
    order = {
        "a": 0,  # Asset index (BTC = 0)
        "b": True,  # isBuy boolean
        "p": "40000",  # Price as string
        "s": "0.001",  # Size as string
        "r": False,  # Reduce only flag
        "t": {"limit": {"tif": "Gtc"}}  # Time in force
    }
    
    action = {
        "type": "order",
        "orders": [order],
        "grouping": "na"  # Normal grouping
    }
    
    nonce = int(time.time() * 1000)  # Timestamp in ms
    
    # Sign the action using the current method
    signature_data = api._sign_action(action, nonce)
    
    # Create the correct payload structure
    correct_payload = {
        "action": action,
        "nonce": nonce,
        "signature": signature_data["signature"]
    }
    
    print("Correct payload structure:")
    print(json.dumps(correct_payload, indent=2))
    print()
    
    print("=== TESTING COMPLETE ===")

if __name__ == "__main__":
    test_correct_payload_format()
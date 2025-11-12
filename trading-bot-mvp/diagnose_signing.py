"""
Diagnostic test to understand the signing format issue
"""

from app.hyperliquid.api import HyperliquidAPI
from app.config import Config
import json


def diagnose_signing_process():
    """Diagnostics to understand the exact signing process"""
    print("=== DIAGNOSIS: Hyperliquid API Signing Process ===\n")
    
    # Use testnet for safer testing
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    print(f"Account address: {api.account_address}")
    print(f"Using testnet: {api.testnet}\n")
    
    # Prepare order data exactly like in place_order method
    coin = "BTC"
    side = "BUY"
    quantity = 0.001
    price = 40000.0
    order_type = 'limit'
    reduce_only = False
    nonce = 1234567890  # Fixed nonce for consistent test
    
    # Create order details exactly as in place_order
    order_details = {
        "asset": coin,
        "isBuy": side.upper() == 'BUY',
        "reduceOnly": reduce_only,
        "sz": float(quantity),
        "orderType": {"limit": {"tif": "Gtc"}} if order_type.lower() == 'limit' else {"market": {}},
        "aon": False  # All or none
    }
    
    # Add limit price only for limit orders
    if order_type.lower() == 'limit':
        order_details["limitPx"] = float(price)

    # Create the action with the proper format for signature
    action = {
        "type": "order",
        "order": order_details
    }
    
    print("Action to be signed:")
    print(json.dumps(action, indent=2))
    print()
    
    # Step 1: Create action string exactly as done in _sign_action
    action_str = json.dumps(action, separators=(',', ':'), sort_keys=True)
    print(f"Action JSON string: {action_str}")
    
    # Step 2: Concatenate with nonce
    message_text = action_str + str(nonce) 
    print(f"Message text (action + nonce): {message_text}")
    
    # Step 3: Create the signature
    signature_result = api._sign_action(action, nonce)
    print(f"Generated signature: {signature_result['signature']}")
    
    # Step 4: Create full payload as would be sent
    payload = {
        "action": action,
        "nonce": nonce,
        "signature": signature_result["signature"],
        "account": {
            "owner": api.account_address,
            "number": 0
        }
    }
    
    print("\nFull payload that would be sent:")
    print(json.dumps(payload, indent=2))
    
    print("\n=== DIAGNOSIS COMPLETE ===")
    print("If this works, the issue is not with signing format")
    print("If this fails, the issue may be with the payload structure or server-side validation")


if __name__ == "__main__":
    diagnose_signing_process()
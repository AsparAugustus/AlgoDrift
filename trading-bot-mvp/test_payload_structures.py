import json
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config
import time

def test_different_payload_structures():
    """Test different payload structures to find one that doesn't cause deserialization error"""
    
    api = HyperliquidAPI(
        account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
        private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
        testnet=True
    )
    
    # Prepare a basic order
    coin = 'BTC'
    side = 'BUY'
    quantity = 0.001
    price = 40000.0
    order_type = 'limit'
    nonce = int(time.time() * 1000)
    
    # Create the standard order action
    order_details = {
        "asset": coin,
        "isBuy": side.upper() == 'BUY',
        "reduceOnly": False,
        "sz": float(quantity),
        "orderType": {"limit": {"tif": "Gtc"}} if order_type.lower() == 'limit' else {"market": {}},
        "aon": False
    }
    
    if order_type.lower() == 'limit':
        order_details["limitPx"] = float(price)

    action = {
        "type": "order",
        "order": order_details
    }
    
    # Sign the action using the current method
    signature_data = api._sign_action(action, nonce)
    
    print("Testing different payload formats...")
    
    # Test different payload variations
    payload_variations = [
        {
            "name": "Original format",
            "payload": {
                "action": action,
                "nonce": nonce,
                "signature": signature_data["signature"],
                "account": {
                    "owner": api.account_address,
                    "number": 0
                }
            }
        },
        {
            "name": "Directly embedded order format",
            "payload": {
                "type": action["type"],
                "order": action["order"],
                "nonce": nonce,
                "signature": signature_data["signature"],
                "account": {
                    "owner": api.account_address,
                    "number": 0
                }
            }
        },
        {
            "name": "With additional fields",
            "payload": {
                "action": action,
                "nonce": nonce,
                "signature": signature_data["signature"],
                "account": {
                    "owner": api.account_address,
                    "number": 0
                },
                "type": "order"
            }
        },
        {
            "name": "Flatten action",
            "payload": {
                **action,  # Expand the action contents
                "nonce": nonce,
                "signature": signature_data["signature"],
                "account": {
                    "owner": api.account_address,
                    "number": 0
                }
            }
        }
    ]
    
    for variation in payload_variations:
        print(f"\nTesting: {variation['name']}")
        print(f"Payload: {json.dumps(variation['payload'], indent=2)}")
        
        try:
            # Just test by calling _make_request directly to see if deserialization error occurs
            result = api._make_request("POST", "/exchange", variation['payload'])
            print(f"  SUCCESS: {result}")
            return True
        except Exception as e:
            error_str = str(e)
            print(f"  RESULT: {e}")
            if "Failed to deserialize the JSON body into the target type" in error_str:
                print("    -> DESERIALIZATION ERROR: Format still not accepted")
            else:
                print("    -> Different error (maybe this format works but has other issues)")
    
    return False

if __name__ == "__main__":
    test_different_payload_structures()
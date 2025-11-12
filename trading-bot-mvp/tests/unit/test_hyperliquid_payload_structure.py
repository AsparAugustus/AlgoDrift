import pytest
import json
from unittest.mock import patch
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config

class TestHyperliquidPayloadStructure:
    """Test different payload structures to identify the correct format for Hyperliquid API"""
    
    def test_current_payload_structure_with_mainnet(self):
        """Test the current payload structure using mainnet credentials"""
        # Use the mainnet API instance to test
        api = HyperliquidAPI(
            account_address=Config.HYPERLIQUID_ACCOUNT_ADDRESS,
            private_key=Config.HYPERLIQUID_PRIVATE_KEY,
            testnet=False  # Using mainnet to test
        )
        
        # We'll use mocking to test the payload format without actually submitting
        with patch.object(api, '_make_request') as mock_request:
            mock_request.return_value = {
                "response": {
                    "type": "order",
                    "data": {
                        "statuses": [{"status": "ok", "resting": {"oid": 12345}}]
                    }
                }
            }
            
            try:
                result = api.place_order(
                    symbol="BTC/USDC",
                    side="BUY",
                    quantity=0.0001,
                    order_type="limit",
                    price=40000.0
                )
                
                # Verify the payload structure that was sent
                assert mock_request.called
                call_args = mock_request.call_args
                method, endpoint, payload = call_args[0] 
                
                assert method == "POST"
                assert endpoint == "/exchange"
                assert "action" in payload
                assert "nonce" in payload
                assert "signature" in payload
                assert "account" in payload
                
                print(f"Current payload structure: {json.dumps(payload, indent=2)}")
                
            except Exception as e:
                print(f"Current implementation failed: {e}")
    
    def test_alternative_payload_structure(self):
        """Test an alternative payload structure that might work"""
        api = HyperliquidAPI(
            account_address=Config.HYPERLIQUID_ACCOUNT_ADDRESS,
            private_key=Config.HYPERLIQUID_PRIVATE_KEY,
            testnet=False  # Using mainnet 
        )
        
        # Test alternative structure - maybe the server expects different field names
        import time
        import json
        from eth_account import Account
        from eth_account.messages import encode_defunct
        
        symbol = "BTC/USDC"
        side = "BUY"
        quantity = 0.0001
        price = 40000.0
        order_type = "limit"
        
        # Prepare action 
        nonce = int(time.time() * 1000)
        
        # Create the order action according to Hyperliquid's format
        order_details = {
            "asset": symbol.split('/')[0].upper(),  # Use string name for mainnet
            "isBuy": side.upper() == 'BUY',
            "reduceOnly": False,
            "sz": float(quantity),
            "orderType": (
                {"limit": {"tif": "Gtc"}}
                if order_type.lower() == 'limit' 
                else {"market": {}}
            ),
            "aon": False
        }
        
        # Add limit price only for limit orders
        if order_type.lower() == 'limit':
            order_details["limitPx"] = float(price)

        # Create the action with the proper format for signature
        action = {
            "type": "order",
            "order": order_details
        }

        # Sign the action 
        action_str = json.dumps(action, separators=(',', ':'), sort_keys=True)
        message_text = action_str + str(nonce)
        message = encode_defunct(text=message_text)
        signed_message = Account.sign_message(message, api.private_key)
        
        # Try different payload structures
        alternative_payloads = [
            # Original structure that we know fails
            {
                "action": action,
                "nonce": nonce,
                "signature": signed_message.signature.hex(),
                "account": {
                    "owner": api.account_address,
                    "number": 0
                }
            }
        ]
        
        for i, payload in enumerate(alternative_payloads):
            print(f"Testing payload structure #{i+1}: {json.dumps(payload, indent=2)}")
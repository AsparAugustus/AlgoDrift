"""
TDD Test for Hyperliquid payload format based on payload.txt specifications
"""
import pytest
import json
from unittest.mock import patch, MagicMock
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config


class TestHyperliquidPayloadFormatTDD:
    """TDD tests for correct Hyperliquid API payload format"""

    def setup_method(self):
        """Setup method for each test"""
        self.api = HyperliquidAPI(
            account_address=Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
            private_key=Config.HYPE_TESTNET_PRIVATE_KEY,
            testnet=True
        )

    def test_place_order_uses_correct_format_from_payload_txt(self):
        """Test that place_order uses the correct format from payload.txt"""
        # Mock _make_request to capture the payload instead of sending to server
        with patch.object(self.api, '_make_request') as mock_request:
            mock_request.return_value = {
                "status": "ok",
                "response": {"statuses": [{"status": "ok"}]}
            }

            # Place a test order
            result = self.api.place_order(
                symbol="BTC/USDC",
                side="BUY",
                quantity=0.001,
                order_type="limit",
                price=40000.0
            )

            # Verify that _make_request was called
            assert mock_request.called
            call_args = mock_request.call_args
            method, endpoint, payload = call_args[0]

            # Verify the correct HTTP method and endpoint
            assert method == "POST"
            assert endpoint == "/exchange"

            # Verify the correct payload structure from payload.txt
            assert "action" in payload
            assert "nonce" in payload
            assert "signature" in payload

            # Verify action has correct structure
            action = payload["action"]
            assert action["type"] == "order"
            assert "orders" in action  # Should be plural 'orders', not 'order'
            assert "grouping" in action
            assert action["grouping"] == "na"

            # Verify the order structure has correct field names from payload.txt
            orders = action["orders"]
            assert len(orders) == 1
            order = orders[0]

            # Check for required fields from payload.txt
            assert "a" in order  # asset index
            assert "b" in order  # isBuy
            assert "p" in order  # price
            assert "s" in order  # size
            assert "r" in order  # reduceOnly
            assert "t" in order  # time-in-force

            # Verify field types
            assert isinstance(order["a"], int)  # asset should be index
            assert isinstance(order["b"], bool)  # isBuy should be boolean
            assert isinstance(order["p"], str)  # price should be string
            assert isinstance(order["s"], str)  # size should be string
            assert isinstance(order["r"], bool)  # reduceOnly should be boolean
            assert isinstance(order["t"], dict)  # time-in-force should be dict

            print(f"✅ Correct payload format verified: {json.dumps(payload, indent=2)}")

    def test_cancel_order_uses_correct_format_from_payload_txt(self):
        """Test that cancel_order uses the correct format from payload.txt"""
        with patch.object(self.api, '_make_request') as mock_request:
            mock_request.return_value = {
                "status": "ok",
                "response": {"statuses": [{"status": "ok"}]}
            }

            # Cancel a test order
            result = self.api.cancel_order("12345", "BTC/USDC")

            # Verify that _make_request was called
            assert mock_request.called
            call_args = mock_request.call_args
            method, endpoint, payload = call_args[0]

            # Verify the correct HTTP method and endpoint
            assert method == "POST"
            assert endpoint == "/exchange"

            # Verify cancel action has correct structure from payload.txt
            assert "action" in payload
            assert "nonce" in payload
            assert "signature" in payload

            action = payload["action"]
            assert action["type"] == "cancel"
            assert "cancels" in action  # Should be plural 'cancels', not 'cancel'

            # Verify the cancel structure has correct field names
            cancels = action["cancels"]
            assert len(cancels) >= 1
            cancel = cancels[0]

            assert "a" in cancel  # asset
            assert "o" in cancel  # order ID

            print(f"✅ Correct cancel payload format verified: {json.dumps(payload, indent=2)}")

    def test_order_payload_contains_required_fields_for_different_order_types(self):
        """Test that order payloads contain all required fields for different order types"""
        for order_type in ["limit", "market"]:
            with patch.object(self.api, '_make_request') as mock_request:
                mock_request.return_value = {
                    "status": "ok",
                    "response": {"statuses": [{"status": "ok"}]}
                }

                # Place order with specified type
                if order_type == "limit":
                    self.api.place_order(
                        symbol="BTC/USDC",
                        side="BUY",
                        quantity=0.001,
                        order_type=order_type,
                        price=40000.0
                    )
                else:  # market order
                    self.api.place_order(
                        symbol="BTC/USDC",
                        side="BUY",
                        quantity=0.001,
                        order_type=order_type
                    )

                # Verify the payload
                assert mock_request.called
                call_args = mock_request.call_args
                _, _, payload = call_args[0]

                action = payload["action"]
                order = action["orders"][0]

                # Common fields
                assert isinstance(order["a"], int)  # asset index
                assert isinstance(order["b"], bool)  # isBuy
                assert isinstance(order["s"], str)  # size (string)
                assert isinstance(order["r"], bool)  # reduceOnly

                # Price should be string even for market orders (if no price needed, it should be "0")
                assert isinstance(order["p"], str)

                # Time-in-force should be appropriate for order type
                assert isinstance(order["t"], dict)
                if order_type == "limit":
                    assert "limit" in order["t"]
                    assert order["t"]["limit"]["tif"] in ["Gtc", "Ioc", "Alo"]
                else:  # market
                    assert "market" in order["t"]

    def test_nonce_is_properly_formatted(self):
        """Test that nonce is a proper timestamp in milliseconds"""
        with patch.object(self.api, '_make_request') as mock_request:
            mock_request.return_value = {
                "status": "ok",
                "response": {"statuses": [{"status": "ok"}]}
            }

            self.api.place_order(
                symbol="BTC/USDC",
                side="BUY",
                quantity=0.001,
                order_type="limit",
                price=40000.0
            )

            call_args = mock_request.call_args
            _, _, payload = call_args[0]

            nonce = payload["nonce"]
            # Nonce should be a timestamp in milliseconds (typically 13 digits for current time)
            assert isinstance(nonce, int)
            assert len(str(nonce)) == 13  # 13 digits for millisecond timestamp

    def test_no_extra_fields_in_payload(self):
        """Test that payload doesn't contain extra fields not specified in payload.txt
        This is important as per payload.txt warning about "No Unused/Optional Fields" """
        with patch.object(self.api, '_make_request') as mock_request:
            mock_request.return_value = {
                "status": "ok",
                "response": {"statuses": [{"status": "ok"}]}
            }

            self.api.place_order(
                symbol="BTC/USDC",
                side="BUY",
                quantity=0.001,
                order_type="limit",
                price=40000.0
            )

            call_args = mock_request.call_args
            _, _, payload = call_args[0]

            # Check top-level keys - should only have action, nonce, signature
            allowed_keys = {"action", "nonce", "signature"}
            actual_keys = set(payload.keys())
            extra_keys = actual_keys - allowed_keys
            assert extra_keys == set(), f"Found extra keys in payload: {extra_keys}"

            # Check action keys - should only have type, orders, grouping for order action
            action = payload["action"]
            if action["type"] == "order":
                allowed_action_keys = {"type", "orders", "grouping"}
                actual_action_keys = set(action.keys())
                extra_action_keys = actual_action_keys - allowed_action_keys
                assert extra_action_keys == set(), f"Found extra keys in action: {extra_action_keys}"

            # Check order keys - should only have a, b, p, s, r, t
            order = action["orders"][0]
            allowed_order_keys = {"a", "b", "p", "s", "r", "t"}
            actual_order_keys = set(order.keys())
            extra_order_keys = actual_order_keys - allowed_order_keys
            assert extra_order_keys == set(), f"Found extra keys in order: {extra_order_keys}"

            print(f"✅ No extra fields found in payload: {json.dumps(payload, indent=2)}")
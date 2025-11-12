"""
Hyperliquid CCXT Compatibility Module
This module provides a CCXT-like interface for Hyperliquid API
"""
import pandas as pd
from typing import Dict, List, Optional, Any
from app.hyperliquid.api import HyperliquidAPI


class HyperliquidCCXTAdapter:
    """
    Adapter class to provide CCXT-like interface for Hyperliquid API
    This allows the Hyperliquid API to work with existing code that expects CCXT patterns
    """
    
    def __init__(self, account_address: str, private_key: str, testnet: bool = True):
        self.hyperliquid = HyperliquidAPI(account_address, private_key, testnet)
        self.has_fetchOHLCV = True
        self.has_createOrder = True
        self.has_fetchBalance = True
        self.has_fetchOpenOrders = True
        self.has_fetchPositions = True
    
    def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str = '15m',
        limit: int = 100
    ) -> List[List]:
        """
        CCXT-compatible OHLCV fetching method
        Returns list of lists in the format [timestamp, open, high, low, close, volume]
        """
        df = self.hyperliquid.fetch_ohlcv(symbol, timeframe, limit)
        
        # Convert DataFrame to list of lists as expected by CCXT
        result = []
        for _, row in df.iterrows():
            result.append([
                int(row['timestamp']),
                float(row['open']),
                float(row['high']),
                float(row['low']),
                float(row['close']),
                float(row['volume'])
            ])
        
        return result
    
    def create_order(
        self,
        symbol: str,
        order_type: str,
        side: str,
        amount: float,
        price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        CCXT-compatible order creation method
        """
        result = self.hyperliquid.place_order(
            symbol=symbol,
            side=side.upper(),
            quantity=amount,
            order_type=order_type,
            price=price
        )
        
        # Format response to match CCXT structure
        return {
            'id': result.get('order_id', ''),
            'symbol': symbol,
            'type': order_type,
            'side': side.upper(),
            'amount': amount,
            'price': price,
            'timestamp': result.get('timestamp', 0),
            'status': result.get('status', 'open'),
            'info': result
        }
    
    def fetch_balance(self) -> Dict[str, Any]:
        """
        CCXT-compatible balance fetching method
        """
        balance = self.hyperliquid.get_balance()
        
        # Format to match CCXT structure
        return {
            'total': {
                'USDC': balance.get('total_collateral', 0)
            },
            'free': {
                'USDC': balance.get('free_collateral', 0)
            },
            'used': {
                'USDC': balance.get('margin_used', 0)
            },
            'info': balance
        }
    
    def fetch_open_orders(self, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        CCXT-compatible open orders fetching method
        """
        if symbol is None:
            raise ValueError("Symbol must be provided for Hyperliquid")
        
        orders = self.hyperliquid.get_open_orders(symbol)
        
        # Format to match CCXT structure
        result = []
        for order in orders:
            result.append({
                'id': order['order_id'],
                'symbol': symbol,
                'type': 'limit',  # Hyperliquid primarily uses limit orders
                'side': order['side'],
                'amount': order['sz'],
                'price': order['limit_px'],
                'timestamp': order['timestamp'],
                'status': 'open',
                'info': order
            })
        
        return result
    
    def fetch_positions(self, symbols: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        CCXT-compatible positions fetching method
        """
        positions = self.hyperliquid.get_positions()
        
        # Format to match CCXT structure
        result = []
        for pos in positions:
            result.append({
                'info': pos,
                'symbol': f"{pos['coin']}/USDC",
                'contracts': abs(pos['position']['quantity']),
                'contractSize': 1,  # Default contract size
                'side': 'long' if pos['position']['quantity'] > 0 else 'short',
                'notional': abs(pos['position']['quantity']) * pos['position']['entry_px'],
                'leverage': 1,  # Default leverage
                'collateral': pos['position']['margin_used'],
                'entryPrice': pos['position']['entry_px'],
                'markPrice': 0,  # Would need to fetch separately
                'unrealizedPnl': 0,  # Would need to calculate
                'timestamp': 0,  # Would need to get timestamp
            })
        
        return result
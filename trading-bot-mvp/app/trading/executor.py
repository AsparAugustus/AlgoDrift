import logging
from typing import Dict, Optional
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class OrderExecutor:
    """Execute orders on exchange or in paper trading mode"""
    
    def __init__(self, exchange=None, live_mode: bool = False):
        self.exchange = exchange
        self.live_mode = live_mode
        self.positions = {}
        self.orders = []
    
    def place_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        order_type: str = 'market'
    ) -> Dict:
        """
        Place order (live or paper)
        
        Args:
            symbol: Trading pair
            side: 'BUY' or 'SHORT'
            quantity: Order quantity
            price: Entry price
            order_type: 'market' or 'limit'
            
        Returns:
            Order dictionary
        """
        order = {
            'order_id': str(uuid.uuid4()),
            'symbol': symbol,
            'side': side,
            'quantity': quantity,
            'price': price,
            'type': order_type,
            'timestamp': datetime.now(),
            'status': 'filled' if self.live_mode is False else 'pending',
        }
        
        if self.live_mode:
            # Send to real exchange
            logger.info(f"LIVE ORDER: {side} {quantity} {symbol} @ {price}")
            try:
                result = self.exchange.create_order(
                    symbol,
                    order_type,
                    side.lower(),
                    quantity,
                    price if order_type == 'limit' else None
                )
                order.update(result)
            except Exception as e:
                logger.error(f"Order failed: {e}")
                order['status'] = 'failed'
                return order
        else:
            # Paper trading
            logger.debug(f"PAPER TRADE: {side} {quantity} {symbol} @ {price}")
        
        # Track position
        if symbol not in self.positions:
            self.positions[symbol] = {'quantity': 0, 'entry_price': 0}
        
        if side == 'BUY':
            self.positions[symbol]['quantity'] += quantity
            self.positions[symbol]['entry_price'] = price
        else:  # SHORT
            self.positions[symbol]['quantity'] -= quantity
            self.positions[symbol]['entry_price'] = price
        
        self.orders.append(order)
        logger.info(f"Order placed: {order}")
        
        return order
    
    def close_order(
        self,
        symbol: str,
        price: float,
    ) -> Dict:
        """Close position at given price"""
        if symbol not in self.positions:
            logger.warning(f"No position to close for {symbol}")
            return {}
        
        position = self.positions[symbol]
        quantity = position['quantity']
        
        if quantity == 0:
            logger.warning(f"Position already closed for {symbol}")
            return {}
        
        side = 'SHORT' if quantity > 0 else 'BUY'
        
        return self.place_order(symbol, side, abs(quantity), price)
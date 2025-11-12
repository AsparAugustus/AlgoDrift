# Hyperliquid API Module Documentation

This module provides a complete implementation for interacting with the Hyperliquid exchange API within the AlgoDrift trading bot ecosystem. It follows Test-Driven Development (TDD) principles and maintains compatibility with existing CCXT patterns.

## Components

### 1. HyperliquidAPI Class
The main API wrapper class that provides direct access to Hyperliquid's API endpoints.

#### Key Methods:
- `fetch_price(symbol)`: Get current market price
- `fetch_ohlcv(symbol, timeframe, limit)`: Get OHLCV data
- `place_order(symbol, side, quantity, order_type, price)`: Place a new order
- `cancel_order(order_id, symbol)`: Cancel an existing order
- `get_positions()`: Get current positions
- `get_open_orders(symbol)`: Get open orders
- `get_balance()`: Get account balances

### 2. HyperliquidCCXTAdapter Class
Provides a CCXT-compatible interface for the Hyperliquid API, allowing existing code to work with Hyperliquid without modifications.

#### Key Methods:
- `fetch_ohlcv(symbol, timeframe, limit)`: Same as above but in CCXT format
- `create_order(symbol, type, side, amount, price)`: CCXT-compatible order creation
- `fetch_balance()`: CCXT-compatible balance fetch
- `fetch_open_orders(symbol)`: CCXT-compatible open orders fetch
- `fetch_positions()`: CCXT-compatible positions fetch

## Usage

### Direct API Usage:
```python
from app.hyperliquid.api import HyperliquidAPI

api = HyperliquidAPI(
    api_key="your_api_key",
    secret="your_secret",
    testnet=True  # Use testnet for development
)

price = api.fetch_price("BTC/USDC")
ohlcv = api.fetch_ohlcv("BTC/USDC", "1h", 100)
```

### CCXT-Compatible Usage:
```python
from app.hyperliquid.compatibility import HyperliquidCCXTAdapter

adapter = HyperliquidCCXTAdapter(
    api_key="your_api_key",
    secret="your_secret",
    testnet=True
)

# Use with existing CCXT-based code
ohlcv = adapter.fetch_ohlcv("BTC/USDC", "1h", 100)
balance = adapter.fetch_balance()
```

## TDD Approach

All functionality was implemented following TDD principles:
1. Tests were written first to define expected behavior
2. Minimal implementation was built to pass tests
3. Refactoring was done to improve code quality while maintaining test passes

The test suite includes:
- Unit tests for all API methods
- Mock-based tests to avoid real API calls during testing
- Compatibility tests to ensure CCXT interface works as expected

## Configuration

Add the following to your `.env` file:
```
HYPERLIQUID_API_KEY=your_hyperliquid_api_key
HYPERLIQUID_SECRET=your_hyperliquid_secret
```

## Integration with Existing Code

The module is designed to integrate seamlessly with the existing AlgoDrift codebase by following the same patterns as the existing MEXC integration. The CCXT adapter allows reusing existing trading logic without modification.

## Error Handling

The API wrapper includes comprehensive error handling:
- Network errors are caught and logged
- Invalid parameters are validated before API calls
- Authentication failures are handled gracefully
- Rate limiting is implemented to comply with API limits
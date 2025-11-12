# AlgoDrift - Algorithmic Trading Bot

An MVP implementation of a cryptocurrency algorithmic trading bot with mean reversion strategy on extreme moves.

## Overview

This project implements a comprehensive cryptocurrency trading bot with:
- MEXC exchange integration via CCXT
- Mean reversion strategy on extreme moves (15-minute timeframe)
- Backtesting engine for strategy validation
- Risk management with position sizing
- Paper trading and live trading modes
- Full web dashboard with strategy management, backtesting, and live trading interfaces
- RESTful API for all functionality

## Architecture

```
trading-bot-mvp/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
│   ├── database.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── strategies.py
│   │   ├── backtesting.py
│   │   ├── trading.py
│   │   ├── data.py
│   │   └── websocket.py
│   ├── strategies/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── mean_reversion.py
│   │   ├── storage.py
│   │   └── generated/
│   ├── backtesting/
│   │   ├── __init__.py
│   │   ├── engine.py
│   │   └── metrics.py
│   ├── trading/
│   │   ├── __init__.py
│   │   ├── executor.py
│   │   ├── monitor.py
│   │   └── logger.py
│   ├── risk_management/
│   │   ├── __init__.py
│   │   ├── position_sizing.py
│   │   └── stops.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── fetcher.py
│   │   └── cache.py
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── gemini_client.py
│   │   └── strategy_generator.py
│   └── utils/
│       ├── __init__.py
│       ├── indicators.py
│       └── helpers.py
├── static/
│   ├── css/
│   │   ├── base.css
│   │   ├── dashboard.css
│   │   ├── backtest.css
│   │   └── charts.css
│   └── js/
│       ├── api-client.js
│       ├── dashboard.js
│       ├── backtest.js
│       ├── strategy-creator.js
│       ├── charts.js
│       ├── websocket-client.js
│       └── utils.js
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── backtest.html
│   ├── strategy-creator.html
│   ├── strategy-list.html
│   └── charts.html
├── tests/
│   ├── __init__.py
│   ├── unit/
│   │   ├── test_config.py
│   │   ├── test_database.py
│   │   ├── test_data_fetcher.py
│   │   ├── test_indicators.py
│   │   ├── test_mean_reversion_strategy.py
│   │   ├── test_position_sizing.py
│   │   ├── test_backtesting_engine.py
│   │   ├── test_order_execution.py
│   │   ├── test_strategy_storage.py
│   │   └── test_gemini_client.py
│   ├── integration/
│   │   ├── test_data_to_strategy_flow.py
│   │   ├── test_backtest_integration.py
│   │   ├── test_live_trading_flow.py
│   │   ├── test_api_endpoints.py
│   │   └── test_complete_workflow.py
│   └── fixtures/
│       ├── sample_ohlcv_data.json
│       └── mock_exchange.py
├── .env
├── .gitignore
├── requirements.txt
├── README.md
└── run.py
```

## Features

- **Data Fetching**: OHLCV data from MEXC with caching, validation and database storage
- **Technical Indicators**: ATR, Z-Score, SMA, RSI, and more
- **Strategy Framework**: Abstract base strategy with mean reversion implementation
- **Backtesting**: Historical performance simulation with metrics and visualization
- **Risk Management**: Position sizing and stop loss controls
- **Execution**: Paper trading with simulated order execution
- **Web Dashboard**: Full-featured UI for strategy management and backtesting
- **API**: RESTful API for all functionality with comprehensive endpoints

## Setup

1. Clone the repository
2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```
5. Run the application:
   ```bash
   python run.py
   ```

## Web Dashboard

The application provides a comprehensive web interface:

- **Dashboard**: Overview of all strategies, positions, and market data
- **Strategy Management**: Create, edit, and manage trading strategies
- **Backtesting**: Run backtests on historical data with full metrics
- **Live Trading**: Monitor and control live trading operations

## API Endpoints

The application exposes the following API endpoints under `/api/`:

- `GET /api/health` - Health check
- `GET /api/strategies` - List all strategies
- `POST /api/strategies` - Create new strategy
- `GET /api/strategies/{id}` - Get specific strategy
- `DELETE /api/strategies/{id}` - Delete strategy
- `POST /api/backtest` - Run backtest
- `GET /api/trading/positions` - Get active positions
- `POST /api/trading/place_order` - Place new order
- `POST /api/data/ohlcv` - Get OHLCV data

## Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run unit tests
python -m pytest tests/unit/

# Run integration tests
python -m pytest tests/integration/

# Run with coverage
python -m pytest tests/ --cov=app
```

## Configuration

The application uses the following environment variables:
- `MEXC_API_KEY`: MEXC exchange API key
- `MEXC_API_SECRET`: MEXC exchange API secret
- `GEMINI_API_KEY`: Gemini API key (for future NL strategy conversion)
- `DATABASE_URL`: Database connection string
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)
- `LOG_LEVEL`: Logging level (INFO, DEBUG, etc.)
- `LIVE_MODE`: Whether to run in live trading mode (default: false)
- `STARTING_BALANCE`: Initial balance for paper trading (default: 10000)

## Development

This project follows Test-Driven Development (TDD) principles:
1. Write tests first
2. Implement minimum code to pass tests
3. Refactor for better design
4. Repeat

The frontend implementation includes:
- Modularity with separate JavaScript files for different functions
- Responsive design with CSS Grid and Flexbox
- Interactive charts and data visualization
- Real-time data updates via API clients
- Form validation and error handling
- Notification system for user feedback

## Risk Warning

This is an MVP implementation for testing purposes. Only use small amounts when testing live trading as this algorithm may result in financial losses.

## License

MIT
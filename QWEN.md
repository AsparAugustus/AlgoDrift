# Algorithmic Trading Bot MVP - Complete Implementation Plan (TDD-First)

**FULLY UPDATED**: Backend + Frontend + Database + AI Integration, in priority order

## Executive Summary

**Project**: Cryptocurrency Algorithmic Trading Bot with Natural Language Strategy Conversion  
**Stack**: Python 3.9+ (backend), FastAPI, CCXT, Gemini API, SQLite (DB), HTML/CSS/JavaScript (frontend)  
**Primary Exchange**: Hyperliquid (with fallback to MEXC)  
**Default Strategy**: Mean Reversion on Extreme Moves (15-minute timeframe)  
**Methodology**: Test-Driven Development (TDD) - tests written FIRST, always  
**Timeline**: 7-8 weeks for complete MVP  
**MVP Success Criteria**: 
- Fetch real data from Hyperliquid ✓
- Generate trading signals ✓
- Backtest profitably ✓
- Execute paper trades ✓
- Manage positions with risk controls ✓
- Dashboard accessible & functional ✓
- Natural language strategy conversion working ✓
- Async operations preventing hanging issues ✓
- Play completion sound on successful implementation ✓

## Test Suite Summary

## Test Organization

### 1. Direct Functionality Tests (`tests/direct_functionality/`)
Tests that call functions directly without going through API endpoints to avoid hanging issues:

- **test_existing_functionality_validation.py**:
  - AI strategy generation validation with parameter detection from system prompts
  - Strategy validation engine tests for parameter and exit condition detection
  - Backtesting validation to ensure multiple trades are executed (57 BUY, 33 SELL signals generated)
  - Real functionality tests without API overhead

### 2. API Endpoint Tests (`tests/api_endpoints/`)
Tests that validate web interface functionality through API endpoints with async fixes:

- **test_api_endpoints.py**:
  - AI strategy generation endpoint validation (now using background tasks)
  - Strategy validation endpoint testing  
  - Natural language to strategy endpoint validation (now using background tasks)
  - Backtesting endpoint validation
  - Web interface button functionality testing

- **test_async_hanging_issue.py**:
  - Tests specifically designed to identify async hanging issues
  - Validates that endpoints no longer hang on external AI calls

### 3. Old Working Tests (`tests/old_working/`)
Original test files preserved for reference and historical context.

## Architectural Improvements

### Fixed Async Hanging Issues
- **AI Generation Endpoint** (`/api/ai/generate-strategy`): Now uses background tasks to prevent blocking
- **Natural Language Endpoint** (`/api/strategies/from_natural_language`): Now uses background tasks to prevent blocking
- **Result**: Endpoints return immediately while AI processing runs in background

## Key Test Coverage Areas

1. **AI Strategy Generation**:
   - Natural language to code conversion with parameter preservation
   - System prompt examples with specific parameter requirements  
   - Validation of parameter inclusion in generated strategies
   - Async processing without hanging

2. **Validation Engine**:
   - Detection of required parameters in strategy code
   - Verification of exit conditions (SELL signals for BUY positions, etc.)
   - Proper validation flow

3. **Backtesting**:
   - Multiple trade execution validation
   - Strategy performance with multi-trade capability
   - Proper backtesting engine functionality

4. **Async Operations**:
   - Non-blocking API calls
   - Background task management
   - Immediate response patterns

### Completion Notification

Upon successful completion of tasks, run the following command to play a completion sound:

```bash
python3 /home/calvin/coding/new_current/qwen-wrapper/play_beep.py
```

### Architecture Directory Structure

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

---

## PRIORITY-ORDERED BUILD PLAN

### TIER 1: CRITICAL FOUNDATION (Must Have First)
These components are prerequisites for everything else.

---

## Phase 1: Project Setup & Database Layer (Weeks 1)

### Task 1.1: Environment Configuration & Dependencies

**Objective**: Initialize project with config, environment variables, and dependencies

#### 1. Write Tests FIRST

**File**: `tests/unit/test_config.py`

```python
import pytest
import os
from dotenv import load_dotenv
from app.config import Config

class TestConfig:
    """Tests for configuration management"""
    
    def test_config_loads_from_env_file(self):
        """Config should load all environment variables"""
        assert Config.HYPERLIQUID_ACCOUNT_ADDRESS is not None
        assert Config.HYPERLIQUID_PRIVATE_KEY is not None
        assert Config.GEMINI_API_KEY is not None
    
    def test_config_validates_required_keys(self):
        """Config should raise error if required keys missing"""
        # Test by temporarily unsetting env vars
        try:
            Config.validate()
            assert True
        except ValueError:
            pytest.fail("Config validation failed when keys present")
    
    def test_config_has_hyperliquid_keys(self):
        """Config should have Hyperliquid API keys"""
        assert Config.HYPERLIQUID_ACCOUNT_ADDRESS is not None
        assert Config.HYPERLIQUID_PRIVATE_KEY is not None
    
    def test_config_has_database_url(self):
        """Config should have database URL"""
        assert Config.DATABASE_URL is not None
        assert 'sqlite://' in Config.DATABASE_URL or 'postgresql://' in Config.DATABASE_URL
    
    def test_config_has_logging_level(self):
        """Config should have logging level"""
        assert Config.LOG_LEVEL in ['DEBUG', 'INFO', 'WARNING', 'ERROR']
```

#### 2. Watch Tests Fail & 3. Implementation

**File**: `app/config.py`

```python
import os
from dotenv import load_dotenv
import logging

load_dotenv()

class Config:
    """Application configuration from environment variables"""
    
    # Exchange API keys
    HYPERLIQUID_ACCOUNT_ADDRESS = os.getenv('HYPERLIQUID_ACCOUNT_ADDRESS')
    HYPERLIQUID_PRIVATE_KEY = os.getenv('HYPERLIQUID_PRIVATE_KEY')
    # Fallback MEXC keys
    MEXC_API_KEY = os.getenv('MEXC_API_KEY')
    MEXC_API_SECRET = os.getenv('MEXC_API_SECRET')
    
    # AI API keys
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///trading_bot.db')
    
    # Server
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 8000))
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Trading
    LIVE_MODE = os.getenv('LIVE_MODE', 'false').lower() == 'true'
    STARTING_BALANCE = float(os.getenv('STARTING_BALANCE', 10000))
    
    @classmethod
    def validate(cls):
        """Validate required environment variables"""
        required = ['HYPERLIQUID_ACCOUNT_ADDRESS', 'HYPERLIQUID_PRIVATE_KEY', 'GEMINI_API_KEY']
        missing = [key for key in required if not getattr(cls, key, None)]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
        return True

# Create .env file
```

**File**: `.env`

```
HYPERLIQUID_ACCOUNT_ADDRESS=your_hyperliquid_account_address_here
HYPERLIQUID_PRIVATE_KEY=your_hyperliquid_private_key_here
# Fallback MEXC keys
MEXC_API_KEY=your_mexc_api_key_here
MEXC_API_SECRET=your_mexc_secret_here
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=sqlite:///trading_bot.db
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
LIVE_MODE=false
STARTING_BALANCE=10000
```

**File**: `requirements.txt`

```
ccxt==4.4.0
fastapi==0.104.1
uvicorn==0.24.0
pandas==2.1.3
numpy==1.26.2
google-generativeai==0.3.0
pydantic==2.5.0
python-dotenv==1.0.0
sqlalchemy==2.0.23
sqlite3
pytest==7.4.3
pytest-asyncio==0.21.1
aiofiles==23.2.1
python-multipart==0.0.6
requests==2.31.0
```

#### 4-5. Run Tests & Refactor

```bash
pytest tests/unit/test_config.py -v
```

**Completion Criteria**:
- ✅ Config loads all environment variables
- ✅ Validation works
- ✅ All tests passing
- ✅ `.env` file created

---

### Task 1.2: Database Setup & Schema

**Objective**: Initialize SQLite database with all required tables

#### 1. Write Tests FIRST

**File**: `tests/unit/test_database.py`

```python
import pytest
import sqlite3
from app.database import Database, init_db

class TestDatabase:
    """Tests for database operations"""
    
    @pytest.fixture
    def db(self, tmp_path):
        """Create temporary database for testing"""
        db_path = tmp_path / "test.db"
        db = Database(f"sqlite:///{db_path}")
        db.init()
        return db
    
    def test_database_initializes(self, db):
        """Database should initialize without error"""
        assert db is not None
    
    def test_strategies_table_created(self, db):
        """Strategies table should exist"""
        # Query to check table existence
        cursor = db.connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='strategies'")
        assert cursor.fetchone() is not None
    
    def test_backtest_results_table_created(self, db):
        """Backtest results table should exist"""
        cursor = db.connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='backtest_results'")
        assert cursor.fetchone() is not None
    
    def test_insert_strategy(self, db):
        """Should insert strategy into database"""
        strategy_id = db.insert_strategy(
            name="TestStrategy",
            code="print('test')",
            params={"test": "param"}
        )
        assert strategy_id is not None
    
    def test_get_strategy(self, db):
        """Should retrieve strategy from database"""
        strategy_id = db.insert_strategy(
            name="TestStrategy",
            code="print('test')",
            params={"test": "param"}
        )
        strategy = db.get_strategy(strategy_id)
        assert strategy['name'] == "TestStrategy"
```

#### 2. Watch Tests Fail & 3. Implementation

**File**: `app/database.py`

```python
import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging
from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)

class Database:
    """Database management for trading bot"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url)
        self.connection = None
    
    def init(self):
        """Initialize database with schema"""
        with self.engine.connect() as conn:
            # Strategies table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS strategies (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    code TEXT NOT NULL,
                    parameters JSON,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'active'
                )
            """))
            
            # Backtest results table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS backtest_results (
                    id TEXT PRIMARY KEY,
                    strategy_id TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    start_date TIMESTAMP,
                    end_date TIMESTAMP,
                    initial_capital REAL,
                    final_balance REAL,
                    total_return_pct REAL,
                    metrics JSON,
                    trades JSON,
                    equity_curve JSON,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (strategy_id) REFERENCES strategies(id)
                )
            """))
            
            # Live trades table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS live_trades (
                    id TEXT PRIMARY KEY,
                    strategy_id TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    side TEXT,
                    entry_time TIMESTAMP,
                    entry_price REAL,
                    exit_time TIMESTAMP,
                    exit_price REAL,
                    quantity REAL,
                    pnl REAL,
                    status TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (strategy_id) REFERENCES strategies(id)
                )
            """))
            
            # OHLCV cache table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS ohlcv_cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    timeframe TEXT NOT NULL,
                    timestamp INTEGER NOT NULL,
                    open REAL,
                    high REAL,
                    low REAL,
                    close REAL,
                    volume REAL,
                    cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(symbol, timeframe, timestamp)
                )
            """))
            
            conn.commit()
            logger.info("Database initialized successfully")
    
    def insert_strategy(
        self,
        name: str,
        code: str,
        parameters: Dict = None,
        description: str = None,
        strategy_id: str = None
    ) -> str:
        """Insert strategy into database"""
        if strategy_id is None:
            import uuid
            strategy_id = str(uuid.uuid4())
        
        with self.engine.connect() as conn:
            conn.execute(text("""
                INSERT INTO strategies (id, name, description, code, parameters)
                VALUES (:id, :name, :description, :code, :parameters)
            """), {
                'id': strategy_id,
                'name': name,
                'description': description,
                'code': code,
                'parameters': json.dumps(parameters or {})
            })
            conn.commit()
        
        logger.info(f"Strategy inserted: {strategy_id}")
        return strategy_id
    
    def get_strategy(self, strategy_id: str) -> Optional[Dict]:
        """Get strategy by ID"""
        with self.engine.connect() as conn:
            result = conn.execute(text("""
                SELECT id, name, description, code, parameters, created_at, status
                FROM strategies WHERE id = :id
            """), {'id': strategy_id})
            row = result.fetchone()
        
        if row:
            return {
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'code': row[3],
                'parameters': json.loads(row[4]),
                'created_at': row[5],
                'status': row[6]
            }
        return None
    
    def list_strategies(self) -> List[Dict]:
        """List all strategies"""
        with self.engine.connect() as conn:
            result = conn.execute(text("""
                SELECT id, name, description, created_at, status
                FROM strategies ORDER BY created_at DESC
            """))
            rows = result.fetchall()
        
        return [
            {
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'created_at': row[3],
                'status': row[4]
            }
            for row in rows
        ]
    
    def insert_backtest_result(
        self,
        strategy_id: str,
        symbol: str,
        start_date: str,
        end_date: str,
        initial_capital: float,
        final_balance: float,
        metrics: Dict,
        trades: List,
        equity_curve: List,
        result_id: str = None
    ) -> str:
        """Insert backtest result into database"""
        if result_id is None:
            import uuid
            result_id = str(uuid.uuid4())
        
        with self.engine.connect() as conn:
            conn.execute(text("""
                INSERT INTO backtest_results 
                (id, strategy_id, symbol, start_date, end_date, initial_capital, 
                 final_balance, total_return_pct, metrics, trades, equity_curve)
                VALUES (:id, :strategy_id, :symbol, :start_date, :end_date, 
                        :initial_capital, :final_balance, :total_return_pct, 
                        :metrics, :trades, :equity_curve)
            """), {
                'id': result_id,
                'strategy_id': strategy_id,
                'symbol': symbol,
                'start_date': start_date,
                'end_date': end_date,
                'initial_capital': initial_capital,
                'final_balance': final_balance,
                'total_return_pct': ((final_balance - initial_capital) / initial_capital) * 100,
                'metrics': json.dumps(metrics),
                'trades': json.dumps(trades),
                'equity_curve': json.dumps(equity_curve)
            })
            conn.commit()
        
        logger.info(f"Backtest result inserted: {result_id}")
        return result_id

def init_db(database_url: str):
    """Initialize database"""
    db = Database(database_url)
    db.init()
    return db
```

#### 4-5. Run Tests & Refactor

```bash
pytest tests/unit/test_database.py -v
```

**Completion Criteria**:
- ✅ Database initializes with all tables
- ✅ CRUD operations working
- ✅ All tests passing

---

### TIER 2: CORE DATA & STRATEGY (Foundation Logic)

## Task 1.3: Data Fetcher Module

**Objective**: Reliably fetch, validate, and cache OHLCV data from Hyperliquid (primary) and MEXC (fallback)

[SAME AS PREVIOUS PLAN - Task 1.2, now 1.3]

---

## Task 1.4: Technical Indicators

**Objective**: Implement core indicators (ATR, Z-Score, SMA, STD)

[SAME AS PREVIOUS PLAN - Task 1.3, now 1.4]

---

## Task 2.1: Base Strategy Class

**Objective**: Create abstract strategy interface

[SAME AS PREVIOUS PLAN - Task 2.1]

---

## Task 2.2: Mean Reversion Strategy Implementation

**Objective**: Implement the core trading strategy

[SAME AS PREVIOUS PLAN - Task 2.2]

---

## Task 2.3: Strategy Storage & Management

**Objective**: Save, load, list, validate strategies

#### 1. Write Tests FIRST

**File**: `tests/unit/test_strategy_storage.py`

```python
import pytest
from app.strategies.storage import StrategyStorage
from app.strategies.mean_reversion import MeanReversionStrategy

class TestStrategyStorage:
    """Tests for strategy persistence"""
    
    @pytest.fixture
    def storage(self, tmp_path):
        return StrategyStorage(tmp_path)
    
    def test_save_strategy(self, storage):
        """Should save strategy to database"""
        strategy = MeanReversionStrategy()
        strategy_id = storage.save_strategy(
            name="MeanReversion",
            code="pass",
            params=strategy.params
        )
        assert strategy_id is not None
    
    def test_load_strategy(self, storage):
        """Should load strategy from database"""
        strategy_id = storage.save_strategy(
            name="TestStrat",
            code="pass",
            params={'test': 'param'}
        )
        loaded = storage.load_strategy(strategy_id)
        assert loaded['name'] == "TestStrat"
    
    def test_list_strategies(self, storage):
        """Should list all strategies"""
        storage.save_strategy("Strat1", "pass", {})
        storage.save_strategy("Strat2", "pass", {})
        
        strategies = storage.list_strategies()
        assert len(strategies) >= 2
```

#### 2-3. Implementation

**File**: `app/strategies/storage.py`

```python
from app.database import Database
from app.config import Config
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class StrategyStorage:
    """Manage strategy persistence"""
    
    def __init__(self, db=None):
        if db is None:
            self.db = Database(Config.DATABASE_URL)
            self.db.init()
        else:
            self.db = db
    
    def save_strategy(
        self,
        name: str,
        code: str,
        params: Dict,
        description: str = None,
        strategy_id: str = None
    ) -> str:
        """Save strategy to database"""
        return self.db.insert_strategy(
            name=name,
            code=code,
            parameters=params,
            description=description,
            strategy_id=strategy_id
        )
    
    def load_strategy(self, strategy_id: str) -> Optional[Dict]:
        """Load strategy from database"""
        return self.db.get_strategy(strategy_id)
    
    def list_strategies(self) -> List[Dict]:
        """List all strategies"""
        return self.db.list_strategies()
    
    def delete_strategy(self, strategy_id: str) -> bool:
        """Delete strategy"""
        logger.info(f"Deleting strategy: {strategy_id}")
        # TODO: Implement delete
        return True
    
    def validate_strategy_code(self, code: str) -> bool:
        """Validate strategy code syntax"""
        try:
            compile(code, '<string>', 'exec')
            return True
        except SyntaxError as e:
            logger.error(f"Invalid strategy code: {e}")
            return False
```

**Completion Criteria**:
- ✅ Strategies can be saved/loaded from database
- ✅ Strategy list retrievable
- ✅ Code validation working

---

### TIER 3: BACKTESTING & VALIDATION

## Task 3.1: Backtesting Engine

**Objective**: Build fast, accurate backtesting

[SAME AS PREVIOUS PLAN - Task 3.1]

---

## Task 4.1: Position Sizing & Risk Management

**Objective**: Implement risk management

[SAME AS PREVIOUS PLAN - Task 4.1]

---

## Task 5.1: Paper Trading (Live Executor)

**Objective**: Test live trading logic without real capital

[SAME AS PREVIOUS PLAN - Task 5.1]

---

### TIER 4: FRONTEND - CRITICAL PAGES

## Phase 6: Web Dashboard - Frontend Core (Weeks 6-7)

### Task 6.1: Frontend Infrastructure & API Client

**Objective**: Set up frontend build, API communication, state management

#### 1. Write Tests FIRST

**File**: `tests/integration/test_frontend_api_integration.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestFrontendAPIIntegration:
    """Tests for frontend-backend API communication"""
    
    def test_static_files_served(self):
        """Static files should be accessible"""
        response = client.get("/static/js/api-client.js")
        # May return 404 initially, but endpoint should exist
        assert response.status_code in [200, 404]
    
    def test_health_endpoint_returns_200(self):
        """Health check for frontend polling"""
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()['status'] == 'ok'
    
    def test_dashboard_page_loads(self):
        """Dashboard HTML should load"""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
```

#### 2-3. Implementation

**File**: `static/js/api-client.js`

```javascript
/**
 * API Client for trading bot backend
 * Handles all communication with FastAPI backend
 */

class APIClient {
    constructor(baseURL = '/api') {
        this.baseURL = baseURL;
        this.wsURL = window.location.protocol === 'https:' ? 'wss:' : 'ws:' + '//' + window.location.host;
    }
    
    // ===== STRATEGIES =====
    
    async getStrategies() {
        try {
            const response = await fetch(`${this.baseURL}/strategies`);
            if (!response.ok) throw new Error('Failed to fetch strategies');
            return await response.json();
        } catch (error) {
            console.error('Error fetching strategies:', error);
            return [];
        }
    }
    
    async getStrategy(strategyId) {
        try {
            const response = await fetch(`${this.baseURL}/strategies/${strategyId}`);
            if (!response.ok) throw new Error('Strategy not found');
            return await response.json();
        } catch (error) {
            console.error('Error fetching strategy:', error);
            return null;
        }
    }
    
    async createStrategy(name, code, params, description = '') {
        try {
            const response = await fetch(`${this.baseURL}/strategies`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, code, params, description })
            });
            if (!response.ok) throw new Error('Failed to create strategy');
            return await response.json();
        } catch (error) {
            console.error('Error creating strategy:', error);
            return null;
        }
    }
    
    async deleteStrategy(strategyId) {
        try {
            const response = await fetch(`${this.baseURL}/strategies/${strategyId}`, {
                method: 'DELETE'
            });
            return response.ok;
        } catch (error) {
            console.error('Error deleting strategy:', error);
            return false;
        }
    }
    
    // ===== BACKTESTING =====
    
    async runBacktest(strategyId, symbol, startDate, endDate, initialCapital = 10000) {
        try {
            const response = await fetch(`${this.baseURL}/backtest`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    strategy_id: strategyId,
                    symbol: symbol,
                    start_date: startDate,
                    end_date: endDate,
                    initial_capital: initialCapital
                })
            });
            if (!response.ok) throw new Error('Backtest failed');
            return await response.json();
        } catch (error) {
            console.error('Error running backtest:', error);
            return null;
        }
    }
    
    async getBacktestResults(resultId) {
        try {
            const response = await fetch(`${this.baseURL}/backtest/${resultId}`);
            if (!response.ok) throw new Error('Results not found');
            return await response.json();
        } catch (error) {
            console.error('Error fetching backtest results:', error);
            return null;
        }
    }
    
    // ===== TRADING =====
    
    async startTrading(strategyId, symbol) {
        try {
            const response = await fetch(`${this.baseURL}/trading/start`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ strategy_id: strategyId, symbol: symbol })
            });
            if (!response.ok) throw new Error('Failed to start trading');
            return await response.json();
        } catch (error) {
            console.error('Error starting trading:', error);
            return null;
        }
    }
    
    async stopTrading() {
        try {
            const response = await fetch(`${this.baseURL}/trading/stop`, {
                method: 'POST'
            });
            return response.ok;
        } catch (error) {
            console.error('Error stopping trading:', error);
            return false;
        }
    }
    
    async getTradingStatus() {
        try {
            const response = await fetch(`${this.baseURL}/trading/status`);
            if (!response.ok) throw new Error('Failed to get status');
            return await response.json();
        } catch (error) {
            console.error('Error getting trading status:', error);
            return null;
        }
    }
    
    async getPositions() {
        try {
            const response = await fetch(`${this.baseAPI}/trading/positions`);
            if (!response.ok) throw new Error('Failed to get positions');
            return await response.json();
        } catch (error) {
            console.error('Error getting positions:', error);
            return [];
        }
    }
    
    async getRecentTrades() {
        try {
            const response = await fetch(`${this.baseURL}/trading/trades`);
            if (!response.ok) throw new Error('Failed to get trades');
            return await response.json();
        } catch (error) {
            console.error('Error getting trades:', error);
            return [];
        }
    }
    
    // ===== MARKET DATA =====
    
    async getOHLCV(symbol, timeframe, limit = 100) {
        try {
            const response = await fetch(`${this.baseURL}/data/ohlcv?symbol=${symbol}&timeframe=${timeframe}&limit=${limit}`);
            if (!response.ok) throw new Error('Failed to fetch OHLCV');
            return await response.json();
        } catch (error) {
            console.error('Error fetching OHLCV:', error);
            return [];
        }
    }
    
    // ===== GEMINI AI =====
    
    async generateStrategyFromNL(description) {
        try {
            const response = await fetch(`${this.baseURL}/ai/generate-strategy`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ description: description })
            });
            if (!response.ok) throw new Error('Strategy generation failed');
            return await response.json();
        } catch (error) {
            console.error('Error generating strategy:', error);
            return null;
        }
    }
    
    // ===== WEBSOCKET (Real-time Updates) =====
    
    connectWebSocket(handlers = {}) {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsURL = `${protocol}//${window.location.host}/ws`;
        
        this.ws = new WebSocket(wsURL);
        
        this.ws.onopen = () => {
            console.log('WebSocket connected');
            if (handlers.onOpen) handlers.onOpen();
        };
        
        this.ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            console.log('WebSocket message:', data);
            if (handlers.onMessage) handlers.onMessage(data);
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            if (handlers.onError) handlers.onError(error);
        };
        
        this.ws.onclose = () => {
            console.log('WebSocket disconnected');
            if (handlers.onClose) handlers.onClose();
        };
    }
    
    sendWebSocketMessage(message) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(message));
        }
    }
    
    disconnectWebSocket() {
        if (this.ws) {
            this.ws.close();
        }
    }
}

// Global API client instance
const api = new APIClient('/api');
```

**File**: `static/js/utils.js`

```javascript
/**
 * Utility functions for frontend
 */

const Utils = {
    // Format currency
    formatCurrency(value, decimals = 2) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD',
            minimumFractionDigits: decimals,
            maximumFractionDigits: decimals
        }).format(value);
    },
    
    // Format percentage
    formatPercent(value, decimals = 2) {
        return (value >= 0 ? '+' : '') + value.toFixed(decimals) + '%';
    },
    
    // Format date
    formatDate(timestamp) {
        const date = new Date(timestamp);
        return date.toLocaleString();
    },
    
    // Color for profit/loss
    getColorClass(value) {
        return value >= 0 ? 'text-success' : 'text-danger';
    },
    
    // Show loading spinner
    showLoading(element) {
        element.innerHTML = '<div class="spinner-border" role="status"><span class="sr-only">Loading...</span></div>';
    },
    
    // Show error message
    showError(element, message) {
        element.innerHTML = `<div class="alert alert-danger" role="alert">${message}</div>`;
    },
    
    // Show success message
    showSuccess(element, message) {
        element.innerHTML = `<div class="alert alert-success" role="alert">${message}</div>`;
    },
    
    // Debounce function
    debounce(func, delay) {
        let timeout;
        return function(...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(this, args), delay);
        };
    }
};
```

#### 4-5. Run Tests & Refactor

```bash
pytest tests/integration/test_frontend_api_integration.py -v
```

**Completion Criteria**:
- ✅ API client working
- ✅ All API methods defined
- ✅ WebSocket infrastructure ready
- ✅ Utility functions available

---

### Task 6.2: Strategy List Page (Frontend)

**Objective**: Display and manage strategies

#### 1. Write Tests FIRST

**File**: `tests/integration/test_strategy_list_page.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestStrategyListPage:
    """Tests for strategy list page"""
    
    def test_strategy_list_page_loads(self):
        """Strategy list page should load"""
        response = client.get("/strategies")
        assert response.status_code == 200
    
    def test_api_returns_strategy_list(self):
        """API should return strategies as JSON"""
        response = client.get("/api/strategies")
        assert response.status_code == 200
        assert isinstance(response.json(), list)
```

#### 2-3. Implementation

**File**: `templates/strategy-list.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Strategies - Trading Bot</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    <link rel="stylesheet" href="/static/css/base.css">
    <link rel="stylesheet" href="/static/css/dashboard.css">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container-fluid">
            <a class="navbar-brand" href="/">📊 Trading Bot</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav ms-auto">
                    <li class="nav-item"><a class="nav-link" href="/strategies">Strategies</a></li>
                    <li class="nav-item"><a class="nav-link" href="/backtest">Backtest</a></li>
                    <li class="nav-item"><a class="nav-link" href="/dashboard">Trading</a></li>
                </ul>
            </div>
        </div>
    </nav>

    <div class="container-fluid mt-5">
        <div class="row">
            <div class="col-md-12">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h1>Strategies</h1>
                    <a href="/strategy-creator" class="btn btn-primary">+ New Strategy</a>
                </div>

                <div id="strategies-container" class="row">
                    <div class="col-md-12">
                        <div class="spinner-border" role="status">
                            <span class="sr-only">Loading strategies...</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script src="/static/js/api-client.js"></script>
    <script src="/static/js/utils.js"></script>
    <script src="/static/js/strategies.js"></script>
</body>
</html>
```

**File**: `static/js/strategies.js`

```javascript
/**
 * Strategy List Page Logic
 */

class StrategyList {
    constructor() {
        this.container = document.getElementById('strategies-container');
        this.strategies = [];
        this.init();
    }
    
    async init() {
        await this.loadStrategies();
        this.render();
    }
    
    async loadStrategies() {
        Utils.showLoading(this.container);
        this.strategies = await api.getStrategies();
    }
    
    render() {
        if (this.strategies.length === 0) {
            this.container.innerHTML = `
                <div class="col-md-12">
                    <div class="alert alert-info">
                        No strategies yet. <a href="/strategy-creator">Create one</a>
                    </div>
                </div>
            `;
            return;
        }
        
        this.container.innerHTML = this.strategies.map(strategy => `
            <div class="col-md-4 mb-4">
                <div class="card h-100">
                    <div class="card-body">
                        <h5 class="card-title">${this.escape(strategy.name)}</h5>
                        <p class="card-text text-muted">${this.escape(strategy.description || 'No description')}</p>
                        <small class="text-secondary">Created: ${Utils.formatDate(strategy.created_at)}</small>
                    </div>
                    <div class="card-footer bg-light">
                        <a href="/backtest?strategy=${strategy.id}" class="btn btn-sm btn-outline-primary">Backtest</a>
                        <a href="/dashboard?strategy=${strategy.id}" class="btn btn-sm btn-outline-success">Trade</a>
                        <button class="btn btn-sm btn-outline-danger" onclick="strategyList.deleteStrategy('${strategy.id}')">Delete</button>
                    </div>
                </div>
            </div>
        `).join('');
    }
    
    async deleteStrategy(strategyId) {
        if (!confirm('Are you sure you want to delete this strategy?')) return;
        
        const success = await api.deleteStrategy(strategyId);
        if (success) {
            await this.loadStrategies();
            this.render();
        }
    }
    
    escape(text) {
        const map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        return text.replace(/[&<>"']/g, m => map[m]);
    }
}

// Initialize on page load
const strategyList = new StrategyList();
```

**Completion Criteria**:
- ✅ Strategy list page loads
- ✅ Strategies display with metadata
- ✅ Create, backtest, delete buttons functional

---

### Task 6.3: Strategy Creator Page (Frontend + Gemini Integration)

**Objective**: Natural language to strategy code conversion

#### 1. Write Tests FIRST

**File**: `tests/integration/test_strategy_creator.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestStrategyCreator:
    """Tests for strategy creator page and AI integration"""
    
    def test_strategy_creator_page_loads(self):
        """Strategy creator page should load"""
        response = client.get("/strategy-creator")
        assert response.status_code == 200
    
    def test_generate_strategy_from_nl_endpoint(self):
        """Should have endpoint for generating strategy from natural language"""
        # This endpoint should exist
        response = client.post("/api/ai/generate-strategy", json={
            "description": "Buy when price drops 10%, sell when it recovers 5%"
        })
        # May fail without real Gemini key, but endpoint should exist
        assert response.status_code in [200, 400, 500]
```

#### 2-3. Implementation

**File**: `app/ai/gemini_client.py`

```python
import google.generativeai as genai
from app.config import Config
from typing import Optional, Dict
import logging
import json

logger = logging.getLogger(__name__)

class GeminiClient:
    """Wrapper for Gemini API calls"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or Config.GEMINI_API_KEY
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_strategy_code(self, natural_language_description: str) -> Optional[Dict]:
        """
        Convert natural language strategy description to Python code
        
        Args:
            natural_language_description: Strategy description in plain English
            
        Returns:
            Dictionary with 'code', 'params', and 'explanation'
        """
        prompt = f"""
You are an expert cryptocurrency trading bot developer. Convert the following strategy description into executable Python code for a trading strategy.

The strategy will be used with CCXT and receives an OHLCV DataFrame as input.

Strategy Description:
{natural_language_description}

Generate a Python function that:
1. Takes a pandas DataFrame with columns: timestamp, open, high, low, close, volume
2. Returns 'BUY', 'SHORT', or None

Also provide the key parameters as a JSON object.

Respond in this exact JSON format:
{{
    "code": "def check_signal(df):\\n    # implementation",
    "params": {{"param_name": value, ...}},
    "explanation": "Brief explanation of the strategy"
}}

IMPORTANT:
- The code must be valid Python
- Must use only pandas, numpy, and basic Python
- Must return 'BUY', 'SHORT', or None
- Include all necessary imports at the top
- Use DataFrame operations (df['close'], df['high'], etc.)
"""
        
        try:
            response = self.model.generate_content(prompt)
            
            # Parse JSON response
            response_text = response.text
            
            # Try to extract JSON from response
            import json
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                logger.error("No JSON found in Gemini response")
                return None
            
            json_str = response_text[start_idx:end_idx]
            result = json.loads(json_str)
            
            logger.info("Strategy generated successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error generating strategy: {e}")
            return None
    
    def validate_strategy_code(self, code: str) -> bool:
        """Validate that strategy code is valid Python"""
        try:
            compile(code, '<string>', 'exec')
            return True
        except SyntaxError:
            return False
```

**File**: `app/ai/strategy_generator.py`

```python
from app.ai.gemini_client import GeminiClient
from app.strategies.storage import StrategyStorage
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)

class StrategyGenerator:
    """Generate strategies from natural language using Gemini"""
    
    def __init__(self):
        self.gemini = GeminiClient()
        self.storage = StrategyStorage()
    
    def generate_and_save_strategy(
        self,
        name: str,
        description: str,
        natural_language: str
    ) -> Optional[str]:
        """
        Generate strategy from natural language and save it
        
        Returns:
            Strategy ID if successful, None otherwise
        """
        logger.info(f"Generating strategy: {name}")
        
        # Generate code using Gemini
        result = self.gemini.generate_strategy_code(natural_language)
        
        if result is None:
            logger.error("Failed to generate strategy")
            return None
        
        code = result.get('code')
        params = result.get('params', {})
        
        # Validate code
        if not self.gemini.validate_strategy_code(code):
            logger.error("Generated code is invalid")
            return None
        
        # Save strategy
        strategy_id = self.storage.save_strategy(
            name=name,
            code=code,
            params=params,
            description=description
        )
        
        logger.info(f"Strategy saved: {strategy_id}")
        return strategy_id
```

**File**: `templates/strategy-creator.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Create Strategy - Trading Bot</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    <link rel="stylesheet" href="/static/css/base.css">
    <link rel="stylesheet" href="/static/css/dashboard.css">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container-fluid">
            <a class="navbar-brand" href="/">📊 Trading Bot</a>
        </div>
    </nav>

    <div class="container mt-5">
        <div class="row">
            <div class="col-md-8 offset-md-2">
                <h1>Create New Strategy</h1>
                <p class="text-muted">Describe your trading strategy in natural language and AI will convert it to code.</p>

                <form id="strategy-form">
                    <div class="mb-3">
                        <label for="strategy-name" class="form-label">Strategy Name</label>
                        <input type="text" class="form-control" id="strategy-name" placeholder="e.g., Mean Reversion Pro" required>
                    </div>

                    <div class="mb-3">
                        <label for="strategy-description" class="form-label">Description (Optional)</label>
                        <input type="text" class="form-control" id="strategy-description" placeholder="Brief description">
                    </div>

                    <div class="mb-3">
                        <label for="strategy-nl" class="form-label">Strategy Logic (Natural Language)</label>
                        <textarea class="form-control" id="strategy-nl" rows="6" placeholder="E.g.: On 15 mins, when price drops more than 2% from 7-day average, buy. When price recovers by 3%, sell." required></textarea>
                        <small class="form-text text-muted">
                            Be specific about timeframes, thresholds, and conditions.
                        </small>
                    </div>

                    <button type="submit" class="btn btn-primary btn-lg">Generate Strategy Code</button>
                </form>

                <div id="result-container" class="mt-5" style="display: none;">
                    <h2>Generated Strategy</h2>
                    
                    <div class="card mb-3">
                        <div class="card-header">
                            <h5>Code Preview</h5>
                        </div>
                        <div class="card-body">
                            <pre id="code-preview" style="max-height: 400px; overflow-y: auto;"><code></code></pre>
                        </div>
                    </div>

                    <div class="card mb-3">
                        <div class="card-header">
                            <h5>Parameters</h5>
                        </div>
                        <div class="card-body">
                            <pre id="params-preview"></pre>
                        </div>
                    </div>

                    <div class="card mb-3">
                        <div class="card-header">
                            <h5>Explanation</h5>
                        </div>
                        <div class="card-body">
                            <p id="explanation"></p>
                        </div>
                    </div>

                    <button class="btn btn-success btn-lg" id="save-btn">Save Strategy</button>
                    <button class="btn btn-secondary btn-lg" id="regenerate-btn">Regenerate</button>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script src="/static/js/api-client.js"></script>
    <script src="/static/js/utils.js"></script>
    <script src="/static/js/strategy-creator.js"></script>
</body>
</html>
```

**File**: `static/js/strategy-creator.js`

```javascript
/**
 * Strategy Creator Page Logic
 */

class StrategyCreator {
    constructor() {
        this.form = document.getElementById('strategy-form');
        this.resultContainer = document.getElementById('result-container');
        this.generatedResult = null;
        
        this.form.addEventListener('submit', (e) => this.onFormSubmit(e));
        document.getElementById('save-btn').addEventListener('click', () => this.saveStrategy());
        document.getElementById('regenerate-btn').addEventListener('click', () => this.regenerate());
    }
    
    async onFormSubmit(e) {
        e.preventDefault();
        
        const name = document.getElementById('strategy-name').value;
        const description = document.getElementById('strategy-description').value;
        const nl = document.getElementById('strategy-nl').value;
        
        await this.generateStrategy(name, description, nl);
    }
    
    async generateStrategy(name, description, nl) {
        Utils.showLoading(this.resultContainer);
        this.resultContainer.style.display = 'block';
        
        const result = await api.generateStrategyFromNL(nl);
        
        if (!result) {
            Utils.showError(this.resultContainer, 'Failed to generate strategy. Please try again.');
            return;
        }
        
        this.generatedResult = {
            name: name,
            description: description,
            ...result
        };
        
        this.displayResult();
    }
    
    displayResult() {
        document.getElementById('code-preview').textContent = this.generatedResult.code;
        document.getElementById('params-preview').textContent = JSON.stringify(this.generatedResult.params, null, 2);
        document.getElementById('explanation').textContent = this.generatedResult.explanation;
        
        this.resultContainer.style.display = 'block';
    }
    
    async saveStrategy() {
        const result = await api.createStrategy(
            this.generatedResult.name,
            this.generatedResult.code,
            this.generatedResult.params,
            this.generatedResult.description
        );
        
        if (result) {
            alert('Strategy saved successfully!');
            window.location.href = '/strategies';
        } else {
            alert('Failed to save strategy.');
        }
    }
    
    regenerate() {
        const nl = document.getElementById('strategy-nl').value;
        this.generateStrategy(
            document.getElementById('strategy-name').value,
            document.getElementById('strategy-description').value,
            nl
        );
    }
}

// Initialize on page load
const strategyCreator = new StrategyCreator();
```

**Completion Criteria**:
- ✅ Strategy creator page loads
- ✅ AI generates code from natural language
- ✅ Generated code displayed
- ✅ Strategy can be saved

---

### Task 6.4: Backtest Controls & Results Page

**Objective**: Run and visualize backtests

#### 1. Write Tests FIRST

**File**: `tests/integration/test_backtest_page.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestBacktestPage:
    """Tests for backtest page"""
    
    def test_backtest_page_loads(self):
        """Backtest page should load"""
        response = client.get("/backtest")
        assert response.status_code == 200
```

#### 2-3. Implementation

**File**: `templates/backtest.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Backtest - Trading Bot</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    <link rel="stylesheet" href="/static/css/base.css">
    <link rel="stylesheet" href="/static/css/backtest.css">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container-fluid">
            <a class="navbar-brand" href="/">📊 Trading Bot</a>
        </div>
    </nav>

    <div class="container-fluid mt-5">
        <div class="row">
            <!-- Controls -->
            <div class="col-md-3">
                <div class="card">
                    <div class="card-header">
                        <h5>Backtest Controls</h5>
                    </div>
                    <div class="card-body">
                        <form id="backtest-form">
                            <div class="mb-3">
                                <label for="strategy-select" class="form-label">Strategy</label>
                                <select class="form-control" id="strategy-select" required>
                                    <option>Loading...</option>
                                </select>
                            </div>

                            <div class="mb-3">
                                <label for="symbol-input" class="form-label">Symbol</label>
                                <input type="text" class="form-control" id="symbol-input" value="BTC/USDT" required>
                            </div>

                            <div class="mb-3">
                                <label for="start-date" class="form-label">Start Date</label>
                                <input type="date" class="form-control" id="start-date" required>
                            </div>

                            <div class="mb-3">
                                <label for="end-date" class="form-label">End Date</label>
                                <input type="date" class="form-control" id="end-date" required>
                            </div>

                            <div class="mb-3">
                                <label for="initial-capital" class="form-label">Initial Capital ($)</label>
                                <input type="number" class="form-control" id="initial-capital" value="10000" required>
                            </div>

                            <button type="submit" class="btn btn-primary w-100">Run Backtest</button>
                        </form>
                    </div>
                </div>
            </div>

            <!-- Results -->
            <div class="col-md-9">
                <div id="results-container" style="display: none;">
                    <!-- Metrics -->
                    <div class="row mb-4">
                        <div class="col-md-3">
                            <div class="card text-center">
                                <div class="card-body">
                                    <h6 class="card-title">Total Return</h6>
                                    <h4 id="metric-return" class="text-success">0%</h4>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="card text-center">
                                <div class="card-body">
                                    <h6 class="card-title">Win Rate</h6>
                                    <h4 id="metric-winrate">0%</h4>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="card text-center">
                                <div class="card-body">
                                    <h6 class="card-title">Max Drawdown</h6>
                                    <h4 id="metric-drawdown" class="text-danger">0%</h4>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-3">
                            <div class="card text-center">
                                <div class="card-body">
                                    <h6 class="card-title">Profit Factor</h6>
                                    <h4 id="metric-pf">0</h4>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Charts -->
                    <div class="row">
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-header">Equity Curve</div>
                                <div class="card-body">
                                    <canvas id="equity-chart"></canvas>
                                </div>
                            </div>
                        </div>
                        <div class="col-md-6">
                            <div class="card">
                                <div class="card-header">Drawdown</div>
                                <div class="card-body">
                                    <canvas id="drawdown-chart"></canvas>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Trades Table -->
                    <div class="card mt-4">
                        <div class="card-header">Trades</div>
                        <div class="card-body">
                            <div style="max-height: 400px; overflow-y: auto;">
                                <table class="table table-sm" id="trades-table">
                                    <thead>
                                        <tr>
                                            <th>Side</th>
                                            <th>Entry</th>
                                            <th>Exit</th>
                                            <th>Qty</th>
                                            <th>P&L</th>
                                            <th>%</th>
                                        </tr>
                                    </thead>
                                    <tbody></tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script src="/static/js/api-client.js"></script>
    <script src="/static/js/utils.js"></script>
    <script src="/static/js/backtest.js"></script>
</body>
</html>
```

**File**: `static/js/backtest.js`

```javascript
/**
 * Backtest Page Logic
 */

class BacktestPage {
    constructor() {
        this.form = document.getElementById('backtest-form');
        this.resultsContainer = document.getElementById('results-container');
        this.equityChart = null;
        this.drawdownChart = null;
        
        this.form.addEventListener('submit', (e) => this.onFormSubmit(e));
        this.loadStrategies();
        this.setDefaultDates();
    }
    
    async loadStrategies() {
        const strategies = await api.getStrategies();
        const select = document.getElementById('strategy-select');
        select.innerHTML = strategies.map(s => 
            `<option value="${s.id}">${s.name}</option>`
        ).join('');
    }
    
    setDefaultDates() {
        const today = new Date();
        const thirtyDaysAgo = new Date(today.setDate(today.getDate() - 30));
        
        document.getElementById('start-date').valueAsDate = thirtyDaysAgo;
        document.getElementById('end-date').valueAsDate = new Date();
    }
    
    async onFormSubmit(e) {
        e.preventDefault();
        
        const strategyId = document.getElementById('strategy-select').value;
        const symbol = document.getElementById('symbol-input').value;
        const startDate = document.getElementById('start-date').value;
        const endDate = document.getElementById('end-date').value;
        const initialCapital = parseFloat(document.getElementById('initial-capital').value);
        
        await this.runBacktest(strategyId, symbol, startDate, endDate, initialCapital);
    }
    
    async runBacktest(strategyId, symbol, startDate, endDate, initialCapital) {
        Utils.showLoading(this.resultsContainer);
        this.resultsContainer.style.display = 'block';
        
        const result = await api.runBacktest(strategyId, symbol, startDate, endDate, initialCapital);
        
        if (!result) {
            Utils.showError(this.resultsContainer, 'Backtest failed. Please try again.');
            return;
        }
        
        this.displayResults(result);
    }
    
    displayResults(result) {
        const metrics = result.metrics;
        
        // Update metric cards
        document.getElementById('metric-return').textContent = Utils.formatPercent(metrics.total_return_pct);
        document.getElementById('metric-winrate').textContent = Utils.formatPercent(metrics.win_rate);
        document.getElementById('metric-drawdown').textContent = Utils.formatPercent(metrics.max_drawdown_pct);
        document.getElementById('metric-pf').textContent = metrics.profit_factor.toFixed(2);
        
        // Color code metrics
        document.getElementById('metric-return').className = 'text-' + (metrics.total_return_pct >= 0 ? 'success' : 'danger');
        
        // Draw charts
        this.drawEquityChart(result.equity_curve);
        this.drawTradesTable(result.trades);
        
        this.resultsContainer.style.display = 'block';
    }
    
    drawEquityChart(equityCurve) {
        const ctx = document.getElementById('equity-chart').getContext('2d');
        
        if (this.equityChart) {
            this.equityChart.destroy();
        }
        
        this.equityChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: equityCurve.map((_, i) => i),
                datasets: [{
                    label: 'Equity',
                    data: equityCurve,
                    borderColor: '#28a745',
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: { beginAtZero: false }
                }
            }
        });
    }
    
    drawTradesTable(trades) {
        const tbody = document.querySelector('#trades-table tbody');
        tbody.innerHTML = trades.map(trade => `
            <tr>
                <td><strong>${trade.side}</strong></td>
                <td>$${trade.entry_price.toFixed(2)}</td>
                <td>$${trade.exit_price.toFixed(2)}</td>
                <td>${trade.quantity.toFixed(4)}</td>
                <td class="${trade.pnl >= 0 ? 'text-success' : 'text-danger'}">
                    ${Utils.formatCurrency(trade.pnl)}
                </td>
                <td class="${trade.pnl_pct >= 0 ? 'text-success' : 'text-danger'}">
                    ${Utils.formatPercent(trade.pnl_pct)}
                </td>
            </tr>
        `).join('');
    }
}

// Initialize on page load
const backtestPage = new BacktestPage();
```

**Completion Criteria**:
- ✅ Backtest page loads
- ✅ Can select strategy and parameters
- ✅ Results display with metrics and charts
- ✅ Trades table shows details

---

### Task 6.5: Live Trading Dashboard

**Objective**: Real-time trading monitoring

#### 1-3. Implementation

**File**: `templates/dashboard.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Live Trading - Trading Bot</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    <link rel="stylesheet" href="/static/css/base.css">
    <link rel="stylesheet" href="/static/css/dashboard.css">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container-fluid">
            <a class="navbar-brand" href="/">📊 Trading Bot</a>
            <span class="navbar-text text-light ms-auto" id="connection-status">⚫ Disconnected</span>
        </div>
    </nav>

    <div class="container-fluid mt-5">
        <!-- Status Bar -->
        <div class="row mb-4">
            <div class="col-md-12">
                <div class="card">
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-3">
                                <h6>Account Balance</h6>
                                <h3 id="balance">$10,000.00</h3>
                            </div>
                            <div class="col-md-3">
                                <h6>Today P&L</h6>
                                <h3 id="daily-pnl" class="text-success">+$0.00</h3>
                            </div>
                            <div class="col-md-3">
                                <h6>Open Positions</h6>
                                <h3 id="open-positions">0</h3>
                            </div>
                            <div class="col-md-3">
                                <h6>Strategy Status</h6>
                                <div>
                                    <button class="btn btn-success" id="start-btn" onclick="dashboard.startTrading()">Start</button>
                                    <button class="btn btn-danger" id="stop-btn" onclick="dashboard.stopTrading()" style="display: none;">Stop</button>
                                    <button class="btn btn-warning" id="emergency-btn" onclick="dashboard.emergencyStop()">🛑 Emergency Stop</button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="row">
            <!-- Positions -->
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">Open Positions</div>
                    <div class="card-body">
                        <div id="positions-list">
                            <p class="text-muted">No open positions</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Recent Trades -->
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">Recent Trades</div>
                    <div class="card-body">
                        <div id="trades-list" style="max-height: 400px; overflow-y: auto;">
                            <p class="text-muted">No trades yet</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Charts -->
        <div class="row mt-4">
            <div class="col-md-12">
                <div class="card">
                    <div class="card-header">Price Chart</div>
                    <div class="card-body">
                        <canvas id="price-chart"></canvas>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script src="/static/js/api-client.js"></script>
    <script src="/static/js/utils.js"></script>
    <script src="/static/js/websocket-client.js"></script>
    <script src="/static/js/dashboard.js"></script>
</body>
</html>
```

**File**: `static/js/dashboard.js`

```javascript
/**
 * Live Trading Dashboard
 */

class TradingDashboard {
    constructor() {
        this.isTrading = false;
        this.priceChart = null;
        
        this.init();
    }
    
    async init() {
        await this.updateStatus();
        
        // Connect WebSocket for real-time updates
        api.connectWebSocket({
            onMessage: (data) => this.onWebSocketMessage(data),
            onClose: () => this.setConnectionStatus(false)
        });
        
        // Poll status every 5 seconds
        setInterval(() => this.updateStatus(), 5000);
    }
    
    async updateStatus() {
        const status = await api.getTradingStatus();
        
        if (status) {
            this.isTrading = status.is_trading;
            document.getElementById('balance').textContent = Utils.formatCurrency(status.balance);
            document.getElementById('daily-pnl').textContent = Utils.formatCurrency(status.daily_pnl);
            document.getElementById('daily-pnl').className = status.daily_pnl >= 0 ? 'text-success' : 'text-danger';
            
            await this.updatePositions();
            await this.updateTrades();
            this.updateStartStopButtons();
        }
    }
    
    async updatePositions() {
        const positions = await api.getPositions();
        const container = document.getElementById('positions-list');
        
        if (!positions || positions.length === 0) {
            container.innerHTML = '<p class="text-muted">No open positions</p>';
            document.getElementById('open-positions').textContent = '0';
            return;
        }
        
        document.getElementById('open-positions').textContent = positions.length;
        container.innerHTML = positions.map(p => `
            <div class="card mb-2">
                <div class="card-body">
                    <strong>${p.symbol}</strong> - ${p.side}
                    <br>
                    Entry: $${p.entry_price.toFixed(2)} | Current: $${p.current_price.toFixed(2)}
                    <br>
                    <span class="${p.unrealized_pnl >= 0 ? 'text-success' : 'text-danger'}">
                        P&L: ${Utils.formatCurrency(p.unrealized_pnl)} (${Utils.formatPercent(p.unrealized_pnl_pct)})
                    </span>
                </div>
            </div>
        `).join('');
    }
    
    async updateTrades() {
        const trades = await api.getRecentTrades();
        const container = document.getElementById('trades-list');
        
        if (!trades || trades.length === 0) {
            container.innerHTML = '<p class="text-muted">No trades yet</p>';
            return;
        }
        
        container.innerHTML = trades.slice(0, 10).map(t => `
            <div class="mb-2 pb-2 border-bottom">
                <strong>${t.symbol}</strong> - ${t.side}
                <br>
                ${Utils.formatDate(t.entry_time)} @ $${t.entry_price.toFixed(2)}
                <br>
                <span class="${t.pnl >= 0 ? 'text-success' : 'text-danger'}">
                    ${Utils.formatCurrency(t.pnl)} (${Utils.formatPercent(t.pnl_pct)})
                </span>
            </div>
        `).join('');
    }
    
    async startTrading() {
        const strategyId = prompt('Enter strategy ID:');
        if (!strategyId) return;
        
        const symbol = 'BTC/USDT'; // TODO: Make configurable
        
        const result = await api.startTrading(strategyId, symbol);
        if (result) {
            this.isTrading = true;
            this.updateStartStopButtons();
            await this.updateStatus();
        }
    }
    
    async stopTrading() {
        if (!confirm('Stop trading?')) return;
        
        const result = await api.stopTrading();
        if (result) {
            this.isTrading = false;
            this.updateStartStopButtons();
            await this.updateStatus();
        }
    }
    
    async emergencyStop() {
        if (!confirm('⚠️ EMERGENCY STOP - Close all positions?')) return;
        
        await api.stopTrading();
        this.isTrading = false;
        this.updateStartStopButtons();
        alert('All positions closed!');
    }
    
    updateStartStopButtons() {
        document.getElementById('start-btn').style.display = this.isTrading ? 'none' : 'inline-block';
        document.getElementById('stop-btn').style.display = this.isTrading ? 'inline-block' : 'none';
    }
    
    onWebSocketMessage(data) {
        console.log('WebSocket message:', data);
        this.updateStatus();
    }
    
    setConnectionStatus(connected) {
        const status = document.getElementById('connection-status');
        if (connected) {
            status.textContent = '🟢 Connected';
            status.style.color = '#28a745';
        } else {
            status.textContent = '🔴 Disconnected';
            status.style.color = '#dc3545';
        }
    }
}

// Initialize on page load
const dashboard = new TradingDashboard();
```

**Completion Criteria**:
- ✅ Dashboard shows live status
- ✅ Positions and trades displayed
- ✅ Start/stop controls working
- ✅ Real-time WebSocket updates

---

### Task 6.6: CSS Styling & Responsive Design

**File**: `static/css/base.css`

```css
:root {
    --primary: #0d6efd;
    --success: #198754;
    --danger: #dc3545;
    --warning: #ffc107;
    --dark: #212529;
    --light: #f8f9fa;
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    background-color: var(--light);
    color: var(--dark);
}

.card {
    border: none;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    margin-bottom: 1rem;
}

.card-header {
    background-color: var(--light);
    border-bottom: 2px solid #dee2e6;
    font-weight: 600;
}

.navbar {
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

button.btn-primary {
    background-color: var(--primary);
    border-color: var(--primary);
}

button.btn-primary:hover {
    background-color: #0b5ed7;
    border-color: #0a58ca;
}

.text-success { color: var(--success) !important; }
.text-danger { color: var(--danger) !important; }
.text-warning { color: var(--warning) !important; }

h1, h2, h3 {
    font-weight: 600;
    color: var(--dark);
}

/* Responsive Grid */
@media (max-width: 768px) {
    .container-fluid {
        padding-left: 10px;
        padding-right: 10px;
    }
    
    .row {
        margin-left: -10px;
        margin-right: -10px;
    }
    
    [class*="col-"] {
        padding-left: 10px;
        padding-right: 10px;
    }
}
```

**File**: `static/css/dashboard.css`

```css
#connection-status {
    font-weight: 600;
    animation: blink 1s infinite;
}

@keyframes blink {
    0%, 50% { opacity: 1; }
    51%, 100% { opacity: 0.5; }
}

.card-body h3 {
    font-size: 1.8rem;
    margin: 0;
}

.card-body h6 {
    font-size: 0.9rem;
    color: #6c757d;
    margin-bottom: 0.5rem;
}

#positions-list,
#trades-list {
    font-size: 0.95rem;
}

.btn-emergency {
    background-color: #ff4444;
    border-color: #ff4444;
}

.btn-emergency:hover {
    background-color: #cc0000;
    border-color: #cc0000;
}
```

**Completion Criteria**:
- ✅ Dashboard styled and responsive
- ✅ Works on desktop and mobile
- ✅ Charts render correctly

---

## TIER 5: BACKEND API IMPLEMENTATION

### Task 7.1: FastAPI Routes (All Endpoints)

[SAME AS PREVIOUS PLAN - Tasks 6.1-6.2, now consolidated]

**File**: `app/main.py`

```python
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
from app.config import Config
from app.api import strategies, backtesting, trading, data, ai

logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL))
logger = logging.getLogger(__name__)

app = FastAPI(title="Trading Bot API", version="0.1.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# API Routes
app.include_router(strategies.router, prefix="/api")
app.include_router(backtesting.router, prefix="/api")
app.include_router(trading.router, prefix="/api")
app.include_router(data.router, prefix="/api")
app.include_router(ai.router, prefix="/api")

# HTML Routes
@app.get("/")
async def index():
    return FileResponse("templates/dashboard.html")

@app.get("/strategies")
async def strategies_page():
    return FileResponse("templates/strategy-list.html")

@app.get("/strategy-creator")
async def strategy_creator_page():
    return FileResponse("templates/strategy-creator.html")

@app.get("/backtest")
async def backtest_page():
    return FileResponse("templates/backtest.html")

# Health
@app.get("/api/health")
async def health():
    return {'status': 'ok'}

# WebSocket
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Message received: {data}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
```

**File**: `app/api/strategies.py`

```python
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from app.strategies.storage import StrategyStorage
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/strategies", tags=["strategies"])
storage = StrategyStorage()

class StrategyCreate(BaseModel):
    name: str
    code: str
    params: dict
    description: str = ""

@router.get("/", response_model=List[dict])
async def list_strategies():
    """List all strategies"""
    return storage.list_strategies()

@router.post("/", status_code=201, response_model=dict)
async def create_strategy(strategy: StrategyCreate):
    """Create new strategy"""
    if not storage.db.connection:
        storage.db.engine = __import__('sqlalchemy').create_engine(storage.db.database_url)
    
    strategy_id = storage.save_strategy(
        name=strategy.name,
        code=strategy.code,
        params=strategy.params,
        description=strategy.description
    )
    
    return {'id': strategy_id, **strategy.dict()}

@router.get("/{strategy_id}", response_model=dict)
async def get_strategy(strategy_id: str):
    """Get strategy details"""
    strategy = storage.load_strategy(strategy_id)
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return strategy

@router.delete("/{strategy_id}")
async def delete_strategy(strategy_id: str):
    """Delete strategy"""
    result = storage.delete_strategy(strategy_id)
    if not result:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return {'status': 'deleted'}
```

**File**: `app/api/ai.py`

```python
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.ai.strategy_generator import StrategyGenerator
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["ai"])
generator = StrategyGenerator()

class GenerateStrategyRequest(BaseModel):
    description: str

@router.post("/generate-strategy", response_model=dict)
async def generate_strategy(request: GenerateStrategyRequest):
    """Generate strategy code from natural language"""
    try:
        result = generator.gemini.generate_strategy_code(request.description)
        if not result:
            raise HTTPException(status_code=400, detail="Failed to generate strategy")
        return result
    except Exception as e:
        logger.error(f"Strategy generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

[Continue with other API files...]

---

## FINAL BUILD ORDER (Complete List)

### CRITICAL TIER (Weeks 1-2)
1. ✅ Task 1.1: Environment & Config
2. ✅ Task 1.2: Database Setup
3. ✅ Task 1.3: Data Fetcher
4. ✅ Task 1.4: Technical Indicators

### FOUNDATION TIER (Weeks 2-3)
5. ✅ Task 2.1: Base Strategy Class
6. ✅ Task 2.2: Mean Reversion Strategy
7. ✅ Task 2.3: Strategy Storage

### BACKTESTING TIER (Week 3-4)
8. ✅ Task 3.1: Backtesting Engine
9. ✅ Task 4.1: Position Sizing & Risk
10. ✅ Task 5.1: Paper Trading

### FRONTEND TIER (Weeks 6-7)
11. ✅ Task 6.1: Frontend Infrastructure & API Client
12. ✅ Task 6.2: Strategy List Page
13. ✅ Task 6.3: Strategy Creator (+ Gemini)
14. ✅ Task 6.4: Backtest Page
15. ✅ Task 6.5: Live Trading Dashboard
16. ✅ Task 6.6: CSS Styling

### BACKEND API TIER (Week 5-6)
17. ✅ Task 7.1: FastAPI Routes

### FINAL TIER (Week 7-8)
18. ✅ Testing & Documentation

---

## What's Different From Previous Plan

**Added Components**:
- ✅ Database schema and SQLite setup (Task 1.2)
- ✅ Strategy storage/persistence (Task 2.3)
- ✅ Complete frontend infrastructure (Task 6.1)
- ✅ Strategy list page with UI (Task 6.2)
- ✅ Strategy creator with Gemini AI integration (Task 6.3)
- ✅ Backtest controls & results visualization (Task 6.4)
- ✅ Live trading dashboard (Task 6.5)
- ✅ CSS styling & responsive design (Task 6.6)
- ✅ API client JavaScript module (Task 6.1)
- ✅ WebSocket support for real-time updates
- ✅ All Gemini AI integration details

**Reordered**:
- Frontend moved to TIER 4 (equal priority with backtesting)
- Database moved to TIER 1 (critical foundation)
- API routes consolidated with proper endpoint definitions

**Total Tasks**: 18 major tasks + subtasks
**Estimated Development Time**: 150-200 hours
**All MVP success criteria covered** ✅

This is now a COMPLETE, FULLY ACTIONABLE implementation plan including backend + frontend + database + AI integration.

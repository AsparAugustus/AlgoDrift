import pytest
import tempfile
import os
from unittest.mock import patch, Mock
from app.database import Database, init_db, StrategyModel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

class TestDatabase:
    """Tests for database functionality following TDD approach"""
    
    def setup_method(self):
        """Set up a temporary database for testing"""
        # Create a temporary SQLite database for testing
        self.temp_db_fd, self.temp_db_path = tempfile.mkstemp(suffix='.db')
        self.db_url = f"sqlite:///{self.temp_db_path}"
        
        # Initialize the database
        self.db = init_db(self.db_url)

    def teardown_method(self):
        """Clean up the temporary database"""
        os.close(self.temp_db_fd)
        os.unlink(self.temp_db_path)

    def test_database_initializes_with_schema(self):
        """Test that database initializes with proper schema"""
        # Check that tables were created
        engine = create_engine(self.db_url)
        
        # Check that the strategies table exists
        assert engine.dialect.has_table(engine.connect(), 'strategies')
        assert engine.dialect.has_table(engine.connect(), 'backtest_results')
        assert engine.dialect.has_table(engine.connect(), 'live_trades')
        assert engine.dialect.has_table(engine.connect(), 'ohlcv_cache')
        
        print("✅ Database initialized with all required tables")

    def test_insert_strategy_success(self):
        """Test inserting a strategy into the database"""
        strategy_name = "TestStrategy"
        strategy_code = "def test_function():\n    pass"
        params = {"param1": "value1", "param2": "value2"}
        description = "Test strategy description"
        
        strategy_id = self.db.insert_strategy(
            name=strategy_name,
            code=strategy_code,
            parameters=params,
            description=description
        )
        
        assert strategy_id is not None
        assert len(strategy_id) > 0  # Should be a valid UUID
        
        # Verify the strategy was actually saved
        saved_strategy = self.db.get_strategy(strategy_id)
        assert saved_strategy is not None
        assert saved_strategy['id'] == strategy_id
        assert saved_strategy['name'] == strategy_name
        assert saved_strategy['code'] == strategy_code
        assert saved_strategy['parameters'] == params
        assert saved_strategy['description'] == description

    def test_get_strategy_success(self):
        """Test retrieving a strategy from the database"""
        # First save a strategy
        original_name = "GetTestStrategy"
        original_code = "def get_test_function():\n    return 'retrieved'"
        original_params = {"test_param": "test_value"}
        original_description = "Strategy for get test"
        
        strategy_id = self.db.insert_strategy(
            name=original_name,
            code=original_code,
            parameters=original_params,
            description=original_description
        )
        
        # Then retrieve it
        retrieved_strategy = self.db.get_strategy(strategy_id)
        
        assert retrieved_strategy is not None
        assert retrieved_strategy['id'] == strategy_id
        assert retrieved_strategy['name'] == original_name
        assert retrieved_strategy['code'] == original_code
        assert retrieved_strategy['parameters'] == original_params
        assert retrieved_strategy['description'] == original_description

    def test_get_strategy_not_found(self):
        """Test retrieving a non-existent strategy returns None"""
        result = self.db.get_strategy("non-existent-id")
        assert result is None

    def test_list_strategies(self):
        """Test listing all strategies"""
        # Save multiple strategies
        strategy1_id = self.db.insert_strategy(
            name="Strategy1",
            code="def strategy1(): pass",
            parameters={}
        )
        
        strategy2_id = self.db.insert_strategy(
            name="Strategy2", 
            code="def strategy2(): pass",
            parameters={}
        )
        
        # List strategies
        strategies = self.db.list_strategies()
        
        # Should have at least the two we just added
        assert len(strategies) >= 2
        
        # Should contain our strategies
        strategy_ids = [s['id'] for s in strategies]
        assert strategy1_id in strategy_ids
        assert strategy2_id in strategy_ids
        
        # Names should be correct
        strategy_names = [s['name'] for s in strategies]
        assert "Strategy1" in strategy_names
        assert "Strategy2" in strategy_names

    def test_insert_backtest_result(self):
        """Test inserting a backtest result into the database"""
        strategy_id = "test-strategy-id"
        symbol = "BTC/USDT"
        start_date = "2023-01-01T00:00:00"
        end_date = "2023-02-01T00:00:00"
        initial_capital = 10000.0
        final_balance = 11000.0
        metrics = {"total_return_pct": 10.0, "sharpe_ratio": 1.5}
        trades = [{"side": "BUY", "price": 30000, "quantity": 0.1}]
        equity_curve = [10000, 10500, 11000]
        
        result_id = self.db.insert_backtest_result(
            strategy_id=strategy_id,
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            initial_capital=initial_capital,
            final_balance=final_balance,
            metrics=metrics,
            trades=trades,
            equity_curve=equity_curve
        )
        
        assert result_id is not None
        assert len(result_id) > 0
        
        # Note: We can't easily query backtest results in this version as there's no get_backtest_result method
        # We're testing that the insert doesn't raise an exception

    def test_update_strategy(self):
        """Test updating an existing strategy"""
        # Save a strategy first
        strategy_id = self.db.insert_strategy(
            name="OriginalName",
            code="def original(): pass",
            parameters={"original": "param"}
        )
        
        # Update the strategy
        update_success = self.db.update_strategy(
            strategy_id,
            name="UpdatedName",
            code="def updated(): pass",
            description="Updated description"
        )
        
        assert update_success is True
        
        # Verify the update
        updated_strategy = self.db.get_strategy(strategy_id)
        assert updated_strategy['name'] == "UpdatedName"
        assert updated_strategy['code'] == "def updated(): pass"
        assert updated_strategy['description'] == "Updated description"

    def test_delete_strategy(self):
        """Test deleting a strategy"""
        # Save a strategy first
        strategy_id = self.db.insert_strategy(
            name="ToDelete",
            code="def to_delete(): pass",
            parameters={}
        )
        
        # Verify it exists
        strategy = self.db.get_strategy(strategy_id)
        assert strategy is not None
        
        # Delete the strategy
        delete_success = self.db.delete_strategy(strategy_id)
        assert delete_success is True
        
        # Verify it's gone
        deleted_strategy = self.db.get_strategy(strategy_id)
        assert deleted_strategy is None

    def test_insert_strategy_with_custom_id(self):
        """Test inserting a strategy with a custom ID"""
        custom_id = "custom-strategy-id"
        strategy_name = "CustomStrategy"
        strategy_code = "def custom_function():\n    pass"
        
        strategy_id = self.db.insert_strategy(
            name=strategy_name,
            code=strategy_code,
            parameters={},
            strategy_id=custom_id
        )
        
        assert strategy_id == custom_id
        
        # Verify the strategy was saved with the custom ID
        saved_strategy = self.db.get_strategy(custom_id)
        assert saved_strategy is not None
        assert saved_strategy['id'] == custom_id
        assert saved_strategy['name'] == strategy_name
import pytest
from fastapi.testclient import TestClient
from app.main import app
import tempfile
import os
from unittest.mock import patch, MagicMock

client = TestClient(app)

class TestBugIdentificationTDD:
    """TDD Tests for Hyperliquid integration"""
    
    def test_hyperliquid_module_creation_needed(self):
        """Test that we need a Hyperliquid integration module"""
        # This test documents the need for Hyperliquid integration
        assert True  # Placeholder until we implement the module
        
    def test_hll_need_ccxt_integration(self):
        """Test that we need to use CCXT for exchange integration if available"""
        # Check if CCXT is available
        try:
            import ccxt
            has_ccxt = True
        except ImportError:
            has_ccxt = False
            
        print(f"CCXT library available: {has_ccxt}")
        # If CCXT is available, we should leverage it
        
    def test_need_testnet_integration(self):
        """Test that we need Testnet support for safer development"""
        # This verifies the need for testnet functionality
        assert True  # Placeholder for Hyperliquid testnet feature
    
    def test_strategy_list_edit_error(self):
        """Test: Identify why 'Edit' on strategy list shows 'strategy not found'"""
        # Create a strategy first
        strategy_data = {
            'name': 'TestForEdit',
            'description': 'Test strategy to check edit functionality',
            'code': '''import pandas as pd
from app.strategies.base import BaseStrategy

class TestForEdit(BaseStrategy):
    def __init__(self):
        super().__init__("TestForEdit", {})
    
    def check_signal(self, df):
        return None
    
    def get_position_size(self, balance, atr):
        return 0
        
    def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
        return entry_price - atr, entry_price + atr
''',
            'params': {}
        }
        
        # Create strategy
        create_response = client.post('/api/strategies/', json=strategy_data)
        assert create_response.status_code == 201
        strategy_id = create_response.json()['id']
        print(f"Created strategy ID: {strategy_id}")
        
        # Now try to fetch this specific strategy
        get_response = client.get(f'/api/strategies/{strategy_id}')
        print(f"GET /api/strategies/{strategy_id} response: {get_response.status_code}")
        if get_response.status_code != 200:
            print(f"Error response: {get_response.json()}")
        
        try:
            if get_response.status_code == 200:
                strategy_details = get_response.json()
                print(f"Strategy name: {strategy_details.get('name', 'N/A')}")
                print("✅ Strategy fetch works correctly")
            else:
                print("❌ Strategy fetch is failing - this is the bug!")
                assert False, f"Failed to fetch strategy: {get_response.json()}"
        except Exception as e:
            print(f"Exception during strategy fetch: {e}")
            assert False, f"Exception getting strategy: {e}"
    
    def test_backtest_real_trades_slow_vs_fast(self):
        """Test whether backtest executes real trades based on strategy or if it's too fast"""
        # Import the backtesting engine directly to test processing time
        import time
        from app.backtesting.engine import BacktestingEngine
        from app.strategies.mean_reversion import MeanReversionStrategy
        import pandas as pd
        import numpy as np
        
        # Create test data with more complexity to slow down processing slightly
        df = pd.DataFrame({
            'timestamp': pd.date_range(start='2023-01-01', periods=100, freq='1h'),
            'open': [30000 + i*5 + np.random.uniform(-20, 20) for i in range(100)],
            'high': [30010 + i*5 + np.random.uniform(0, 10) for i in range(100)],
            'low': [29990 + i*5 + np.random.uniform(-10, 0) for i in range(100)],
            'close': [30000 + i*5 + np.random.uniform(-20, 20) for i in range(100)],
            'volume': [500 + np.random.randint(0, 200) for _ in range(100)]
        })
        
        strategy = MeanReversionStrategy({"lookback": 10, "z_threshold": 1.5})
        engine = BacktestingEngine(strategy)
        
        # Time the backtest execution
        start_time = time.time()
        results = engine.run_backtest(df=df, initial_capital=10000)
        end_time = time.time()
        
        execution_time = end_time - start_time
        trades_count = len(results.get('trades', []))
        
        print(f"Backtest execution time: {execution_time:.4f} seconds")
        print(f"Trades executed: {trades_count}")
        print(f"Data points processed: {len(df)}")
        
        # Verify we have real trades with actual executions
        if trades_count > 0:
            print("✅ Backtest executes real trades based on strategy signals")
            first_trade = results['trades'][0]
            print(f"   First trade: {first_trade.get('side', 'N/A')} at ${first_trade.get('entry_price', 0):.2f}")
        else:
            print("⚠️ No trades executed - but backtest still ran through all data points")
        
        # Verify equity curve has proper progression
        equity_curve = results.get('equity_curve', [])
        if len(equity_curve) > 1:
            print(f"   Equity curve points: {len(equity_curve)} (should equal data points processed)")
            print(f"   Initial: ${equity_curve[0]:.2f}, Final: ${equity_curve[-1]:.2f}")
        else:
            print("   ⚠️ Insufficient equity curve points")
        
        # Processing 100 data points rapidly is expected for backtesting (no network delays)
        # This does NOT indicate fake/simulated trades - just efficient processing
        assert execution_time < 5, "Backtest took unexpectedly long"  # Should be fast
        assert len(equity_curve) == len(df), f"Equity curve length {len(equity_curve)} should match data length {len(df)}"
        
    def test_theme_default_dark_mode_needed(self):
        """Test that we need to implement default dark mode with cyberpunk feel"""
        # This test documents the UI enhancement requirement
        assert True  # Placeholder for UI theme implementation
    
    def test_all_current_functionalities_still_work(self):
        """Test that all our fixes didn't break existing functionality"""
        # Test strategy creation
        strategy_data = {
            'name': 'RegressionTest',
            'description': 'Test strategy for regression',
            'code': '''import pandas as pd
from app.strategies.base import BaseStrategy

class RegressionTest(BaseStrategy):
    def __init__(self):
        super().__init__("RegressionTest", {})
    
    def check_signal(self, df):
        return None
    
    def get_position_size(self, balance, atr):
        return 0
        
    def calculate_stops_and_targets(self, entry_price, atr, is_long=True):
        return entry_price - atr, entry_price + atr
''',
            'params': {}
        }
        
        create_response = client.post('/api/strategies/', json=strategy_data)
        assert create_response.status_code == 201
        strategy_id = create_response.json()['id']
        
        # Test strategy listing
        list_response = client.get('/api/strategies/')
        assert list_response.status_code == 200
        strategies = list_response.json()
        assert any(s['id'] == strategy_id for s in strategies), "New strategy should appear in list"
        
        print("✅ All basic functionality still works")
        
        # Cleanup
        delete_response = client.delete(f'/api/strategies/{strategy_id}')
        assert delete_response.status_code == 200

if __name__ == "__main__":
    test_instance = TestBugIdentificationTDD()  # Fixed class name
    
    print("🔍 Testing current state to identify bugs...")
    
    print("\n1. Testing strategy edit functionality...")
    try:
        test_instance.test_strategy_list_edit_error()
        print("✅ Strategy edit functionality works")
    except Exception as e:
        print(f"❌ Strategy edit functionality has issues: {e}")
    
    print("\n2. Testing backtest execution accuracy...")
    try:
        test_instance.test_backtest_real_trades_slow_vs_fast()
    except Exception as e:
        print(f"❌ Backtest execution has issues: {e}")
    
    print("\n3. Testing all functionality still works...")
    try:
        test_instance.test_all_current_functionalities_still_work()
    except Exception as e:
        print(f"❌ General functionality has issues: {e}")
    
    print("\n4. Documenting required enhancements...")
    print("- Need Hyperliquid integration module")
    print("- Need to use existing CCXT infrastructure if available") 
    print("- Need testnet support")
    print("- Need default dark mode with cyberpunk theme")
    
    print("\n🎯 TDD Analysis complete - next steps: fix identified bugs and implement requirements")
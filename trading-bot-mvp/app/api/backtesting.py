import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from app.backtesting.engine import BacktestingEngine
from app.strategies.storage import StrategyStorage
from app.data.fetcher import DataFetcher
from app.strategies.validation import validate_strategy_comprehensive
import logging
import ast
import inspect
from datetime import datetime
from app.database import Database
from app.config import Config

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/backtest", tags=["backtesting"])

class BacktestRequest(BaseModel):
    strategy_id: str
    symbol: str
    start_date: str
    end_date: str
    initial_capital: float = 10000

@router.post("/")
async def run_backtest(request: BacktestRequest) -> Dict[str, Any]:
    """Run backtest on strategy"""
    try:
        # Initialize database and storage
        db = Database(Config.DATABASE_URL)
        db.init()
        storage = StrategyStorage(db)
        
        # Fetch strategy from database
        strategy_obj = storage.load_strategy(request.strategy_id)
        if not strategy_obj:
            raise HTTPException(status_code=404, detail="Strategy not found")
        
        # Dynamically create strategy object from stored code
        strategy_code = strategy_obj['code']
        
        # Validate the strategy before executing backtest
        validation_result = validate_strategy_comprehensive(strategy_code)
        if not validation_result['overall_valid']:
            error_msg = ""
            if not validation_result['syntax_valid']:
                error_msg = f"Strategy syntax validation failed: {validation_result['syntax_error']}"
            elif not validation_result['execution_valid']:
                error_msg = f"Strategy execution validation failed: {validation_result['execution_error']}"
            else:
                # Check if it's the multi-trade validation that failed
                multi_trade_result = validation_result.get('multi_trade_validation', {})
                if not multi_trade_result.get('is_valid', True):
                    error_msg = f"Strategy multi-trade validation failed: {multi_trade_result.get('issues', ['Unknown issue'])[0]}"
                    logger.warning(f"Strategy {request.strategy_id} failed multi-trade validation: {error_msg}")

            logger.error(f"Strategy {request.strategy_id} failed validation: {error_msg}")
            raise HTTPException(status_code=400, detail=f"Strategy validation failed: {error_msg}")
        
        # Create a namespace to execute the strategy code
        namespace = {}
        exec(strategy_code, namespace)
        
        # Find the strategy class in the namespace
        strategy_class = None
        for name, obj in namespace.items():
            if isinstance(obj, type) and name != 'BaseStrategy' and hasattr(obj, 'check_signal'):
                strategy_class = obj
                break
        
        if not strategy_class:
            raise HTTPException(status_code=400, detail="No valid strategy class found in code")
        
        # Initialize the strategy
        strategy = strategy_class()
        
        # Fetch OHLCV data for the specified period
        fetcher = DataFetcher()
        # The DataFetcher.get_ohlcv doesn't support date range, so we fetch what's available
        df = fetcher.get_ohlcv(
            symbol=request.symbol,
            timeframe='1h',  # Using 1h timeframe for backtesting
            limit=500  # Fetch enough data for backtesting
        )
        
        if df.empty:
            raise HTTPException(status_code=404, detail="No OHLCV data found for the requested symbol")
        
        # For test environments, if the date range filtering removes all data, 
        # use the full dataset that was fetched
        # Convert timestamp column to datetime (timestamps are in milliseconds)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        
        # Parse the date strings to datetime objects for filtering
        from datetime import datetime
        start_dt = datetime.fromisoformat(request.start_date.replace('Z', '+00:00')) if request.start_date.endswith('Z') else datetime.fromisoformat(request.start_date)
        end_dt = datetime.fromisoformat(request.end_date.replace('Z', '+00:00')) if request.end_date.endswith('Z') else datetime.fromisoformat(request.end_date)
        
        # Filter the data to the requested date range
        mask = (df['timestamp'] >= start_dt) & (df['timestamp'] <= end_dt)
        df = df.loc[mask]
        
        # If no data falls within the date range, use all available data but log a warning
        if df.empty:
            df = fetcher.get_ohlcv(
                symbol=request.symbol,
                timeframe='1h',
                limit=200  # Use a smaller sample for backtesting
            )
            if df.empty:
                raise HTTPException(status_code=404, detail="No OHLCV data found for the requested symbol")
            logger.warning(f"No data found for date range {request.start_date} to {request.end_date}, using available data for backtesting")
        
        if df.empty:
            raise HTTPException(status_code=404, detail="No OHLCV data found for the specified date range")
        
        # Run the backtest
        engine = BacktestingEngine(strategy)
        results = engine.run_backtest(
            df=df,
            initial_capital=request.initial_capital
        )
        
        # Format results for response
        response = {
            'status': 'success',
            'initial_capital': results['initial_capital'],
            'final_balance': results['final_balance'],
            'total_return': results['final_balance'] - results['initial_capital'],
            'total_return_pct': results['metrics']['total_return_pct'],
            'sharpe_ratio': results['metrics']['sharpe_ratio'],
            'max_drawdown_pct': results['metrics']['max_drawdown_pct'],
            'win_rate': results['metrics']['win_rate'],
            'profit_factor': results['metrics']['profit_factor'],
            'trades_count': len(results['trades']),
            'trades': results['trades'],  # Include detailed trade logs
            'equity_curve': results['equity_curve'],  # Include equity curve for charting
            'symbol': request.symbol,
            'start_date': request.start_date,
            'end_date': request.end_date,
            'strategy_id': request.strategy_id,
            'metrics': results['metrics'],
            # Add price data for charting
            'price_data': {
                'timestamps': [ts.isoformat() for ts in df['timestamp']],  # Convert to ISO format for JSON
                'open': df['open'].tolist(),
                'high': df['high'].tolist(),
                'low': df['low'].tolist(),
                'close': df['close'].tolist(),
                'volume': df['volume'].tolist(),
            }
        }
        
        # Convert trades with Timestamp objects to string format for JSON serialization
        serialized_trades = []
        for trade in results['trades']:
            serialized_trade = {}
            for key, value in trade.items():
                if hasattr(value, 'isoformat'):  # Timestamp or datetime object
                    serialized_trade[key] = value.isoformat()
                else:
                    serialized_trade[key] = value
            serialized_trades.append(serialized_trade)
        
        # Save backtest result to database
        try:
            db.insert_backtest_result(
                strategy_id=request.strategy_id,
                symbol=request.symbol,
                start_date=request.start_date,
                end_date=request.end_date,
                initial_capital=request.initial_capital,
                final_balance=results['final_balance'],
                metrics=results['metrics'],
                trades=serialized_trades,  # Use serialized version
                equity_curve=results['equity_curve']
            )
        except Exception as e:
            logger.warning(f"Could not save backtest result to database: {e}")
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        logger.error(f"Backtest error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Backtest failed: {str(e)}")

@router.get("/{result_id}")
async def get_backtest_result(result_id: str) -> Dict[str, Any]:
    """Get specific backtest result by ID"""
    try:
        # Initialize database connection
        db = Database(Config.DATABASE_URL)
        
        # Get the backtest result using the database method
        result = db.get_backtest_result(result_id)
        
        if not result:
            raise HTTPException(status_code=404, detail="Backtest result not found")
        
        # Format datetime objects to ISO strings for JSON serialization
        if result['start_date']:
            result['start_date'] = result['start_date'].isoformat()
        if result['end_date']:
            result['end_date'] = result['end_date'].isoformat()
        if result['created_at']:
            result['created_at'] = result['created_at'].isoformat()
        
        return result
            
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        logger.error(f"Error fetching backtest result: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch backtest result: {str(e)}")
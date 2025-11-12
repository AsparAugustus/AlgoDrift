import pandas as pd
import numpy as np
from typing import List, Dict, Any
import logging
from app.utils.indicators import Indicators
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config

logger = logging.getLogger(__name__)

class BacktestingEngine:
    """Backtest trading strategies on historical data"""

    def __init__(self, strategy):
        # Wrap the strategy to ensure it has required attributes/methods for backtesting
        self.strategy = self._wrap_strategy(strategy)
        self.trades = []
        
        # Initialize Hyperliquid API as the default data source
        try:
            self.hyperliquid_api = HyperliquidAPI(
                account_address=Config.HYPERLIQUID_ACCOUNT_ADDRESS or Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
                private_key=Config.HYPERLIQUID_PRIVATE_KEY or Config.HYPE_TESTNET_PRIVATE_KEY,
                testnet=True  # Default to testnet for safety
            )
            logger.info("Initialized Hyperliquid API for backtesting")
        except Exception as e:
            logger.warning(f"Could not initialize Hyperliquid API: {e}. Will use fallback data source.")
            self.hyperliquid_api = None
    
    def _wrap_strategy(self, strategy):
        """Wrap strategy to ensure it has all required attributes/methods for backtesting"""
        # If the strategy doesn't have a params attribute, add a default one
        if not hasattr(strategy, 'params'):
            strategy.params = getattr(strategy, 'params', {})

        # Ensure default params for timeframe and exchange
        if 'timeframe' not in strategy.params:
            strategy.params['timeframe'] = '15m'  # Default to 15-minute timeframe
        if 'exchange' not in strategy.params:
            strategy.params['exchange'] = 'Hyperliquid'  # Default to Hyperliquid

        # If the strategy doesn't have calculate_stops_and_targets method, add a default one
        if not hasattr(strategy, 'calculate_stops_and_targets'):
            def default_calculate_stops_and_targets(entry_price, atr, is_long=True):
                # Default implementation: stop loss at 2% from entry, take profit at 4% from entry
                stop_distance = atr * 2.0  # Use ATR-based stop distance
                tp_distance = atr * 3.0    # Take profit at 3x ATR
                
                if is_long:
                    stop_loss = entry_price - stop_distance
                    take_profit = entry_price + tp_distance
                else:  # Short position
                    stop_loss = entry_price + stop_distance
                    take_profit = entry_price - tp_distance
                
                return stop_loss, take_profit
            
            strategy.calculate_stops_and_targets = default_calculate_stops_and_targets
        
        # If the strategy's get_position_size method has the wrong signature,
        # create a wrapper that adapts it
        original_get_position_size = getattr(strategy, 'get_position_size', None)
        if original_get_position_size:
            def wrapped_get_position_size(balance, atr, entry_price=None):
                # Try to call with 3 arguments first (current expected signature)
                try:
                    return original_get_position_size(balance, atr, entry_price)
                except TypeError:
                    # If that fails, try with 2 arguments (legacy signature)
                    try:
                        return original_get_position_size(balance, atr)
                    except TypeError:
                        # If both fail, return a default position size
                        return min(balance * 0.01, balance / 10)  # 1% of balance or 1/10 of balance
            
            strategy.get_position_size = wrapped_get_position_size
        else:
            # If the strategy doesn't have get_position_size method, add a default one
            def default_get_position_size(balance, atr, entry_price=None):
                return min(balance * 0.01, balance / 10)  # 1% of balance or 1/10 of balance

            strategy.get_position_size = default_get_position_size
        
        return strategy

    def run_backtest(
        self,
        df: pd.DataFrame,
        initial_capital: float = 10000,
        commission: float = 0.001,
    ) -> Dict[str, Any]:
        """
        Run backtest on historical OHLCV data

        Args:
            df: OHLCV DataFrame
            initial_capital: Starting account balance
            commission: Commission per trade (0.1% = 0.001)

        Returns:
            Dictionary with trades, metrics, equity curve
        """
        self.trades = []
        balance = initial_capital
        equity_curve = []  # Will store equity value for each time step
        position = None  # {'side': 'BUY'/'SHORT', 'entry_idx': i, 'quantity': q, ...}

        logger.info(f"Starting backtest with ${balance:,.2f} initial capital")

        # Iterate through each candle and maintain equity curve for every step
        for idx in range(len(df)):
            current_data = df.iloc[:idx+1]
            current_candle = df.iloc[idx]

            # Calculate current portfolio value (cash + value of open positions)
            current_portfolio_value = balance  # Start with cash
            if position:
                # Add value of open position to portfolio value
                if position['side'] == 'BUY':
                    pnl = (current_candle['close'] - position['entry_price']) * position['quantity']
                else:  # SHORT
                    pnl = (position['entry_price'] - current_candle['close']) * position['quantity']
                current_portfolio_value += pnl

            # Add current portfolio value to equity curve
            equity_curve.append(current_portfolio_value)

            # Check for exit signal (if position open)
            if position:
                # Check price-based exits (SL/TP) first
                exit_price = self._check_exit(position, current_candle, df)
                
                # If no price-based exit, also check for signal-based exit
                # A signal-based exit is when we get an opposite signal (e.g., SELL while in BUY position)
                if not exit_price:
                    try:
                        signal = self.strategy.check_signal(current_data)
                        logger.debug(f"Checking signal-based exit at {current_candle.name}: {signal}")
                        # If we're in a BUY position and get a SELL signal, consider exiting
                        # If we're in a SELL position and get a BUY signal, consider exiting
                        # Also validate that signal is a valid value
                        if signal and signal in ['BUY', 'SELL'] and (
                                (position['side'] == 'BUY' and signal == 'SELL') or 
                                (position['side'] == 'SELL' and signal == 'BUY')
                        ):
                            exit_price = current_candle['close']
                            logger.info(f"Signal-based exit triggered: opposite signal received - {signal}")
                    except Exception as e:
                        logger.error(f"Error in signal-based exit check: {e}")
                        # Continue with price-based exit only if signal checking fails

                if exit_price:
                    # Close position
                    trade = self._close_position(
                        position,
                        exit_price,
                        current_candle['timestamp'],
                        commission
                    )
                    self.trades.append(trade)
                    balance += trade['pnl']
                    position = None
                    logger.info(f"Trade closed: {trade['side']} P&L: ${trade['pnl']:.2f} at ${exit_price:.2f}")
                    logger.info(f"Total trades so far: {len(self.trades)}")
                    logger.info(f"Total trades so far: {len(self.trades)}")

            # Check for entry signal (if no position)
            if not position:
                signal = self.strategy.check_signal(current_data)
                logger.debug(f"Checking entry signal at {current_candle.name}: {signal} (position is {position})")
                if signal:
                    # Calculate ATR for this point in time
                    # Use the ATR calculation from indicators module
                    temp_df = df.iloc[:idx+1]
                    atr_values = Indicators.calculate_atr(temp_df, self.strategy.params.get('atr_period', 14))
                    current_atr = atr_values.iloc[-1] if not pd.isna(atr_values.iloc[-1]) else 2.0

                    position_size = self.strategy.get_position_size(balance, current_atr, current_candle['close'])
                    sl, tp = self.strategy.calculate_stops_and_targets(
                        current_candle['close'],
                        current_atr,
                        is_long=(signal == 'BUY')
                    )

                    position = {
                        'side': signal,
                        'entry_idx': idx,
                        'entry_price': current_candle['close'],
                        'entry_time': current_candle['timestamp'],
                        'quantity': position_size,
                        'stop_loss': sl,
                        'take_profit': tp,
                        'atr': current_atr,
                    }
                    logger.info(f"Position opened: {signal} @ ${position['entry_price']:.2f}")

        # Close any remaining open position
        if position:
            exit_price = df.iloc[-1]['close']
            trade = self._close_position(
                position,
                exit_price,
                df.iloc[-1]['timestamp'],
                commission
            )
            self.trades.append(trade)
            balance += trade['pnl']
            # Update equity curve with final value if needed
            if equity_curve:
                equity_curve[-1] = balance  # Make sure the final value is correct

        # Calculate metrics
        metrics = self._calculate_metrics(initial_capital, equity_curve)

        logger.info(f"Backtest complete. Final balance: ${balance:,.2f}")
        logger.info(f"Total trades: {len(self.trades)}")
        logger.info(f"Metrics: {metrics}")

        return {
            'initial_capital': initial_capital,
            'final_balance': balance,
            'total_return': balance - initial_capital,
            'total_return_pct': ((balance - initial_capital) / initial_capital) * 100,
            'trades': self.trades,
            'metrics': metrics,
            'equity_curve': equity_curve,
        }

    def _check_exit(self, position: Dict, current_candle: pd.Series, df: pd.DataFrame) -> float:
        """Check if position should be exited"""
        if position['side'] == 'BUY':
            # Exit on SL
            if current_candle['low'] <= position['stop_loss']:
                return position['stop_loss']
            # Exit on TP
            if current_candle['high'] >= position['take_profit']:
                return position['take_profit']
        else:  # SHORT
            # Exit on SL
            if current_candle['high'] >= position['stop_loss']:
                return position['stop_loss']
            # Exit on TP
            if current_candle['low'] <= position['take_profit']:
                return position['take_profit']

        return None

    def _close_position(
        self,
        position: Dict,
        exit_price: float,
        exit_time: int,
        commission: float
    ) -> Dict:
        """Close position and calculate P&L"""
        if position['side'] == 'BUY':
            pnl = (exit_price - position['entry_price']) * position['quantity']
        else:  # SHORT
            pnl = (position['entry_price'] - exit_price) * position['quantity']

        # Apply commission
        entry_value = abs(position['entry_price'] * position['quantity'])
        exit_value = abs(exit_price * position['quantity'])
        total_commission = entry_value * commission + exit_value * commission
        pnl -= total_commission

        return {
            'side': position['side'],
            'entry_price': position['entry_price'],
            'exit_price': exit_price,
            'quantity': position['quantity'],
            'entry_time': position['entry_time'],
            'exit_time': exit_time,
            'pnl': pnl,
            'pnl_pct': (pnl / (position['entry_price'] * position['quantity'])) * 100 if position['entry_price'] * position['quantity'] != 0 else 0,
        }

    def _calculate_metrics(self, initial_capital: float, equity_curve: List[float]) -> Dict:
        """Calculate performance metrics"""
        trades = self.trades

        if not trades:
            return {
                'total_return_pct': 0,
                'win_rate': 0,
                'max_drawdown_pct': 0,
                'profit_factor': 0,
                'sharpe_ratio': 0,
                'trades': 0,
            }

        # Win rate
        winning_trades = [t for t in trades if t['pnl'] > 0]
        win_rate = (len(winning_trades) / len(trades)) * 100 if trades else 0

        # Profit factor
        gross_profit = sum(t['pnl'] for t in trades if t['pnl'] > 0)
        gross_loss = abs(sum(t['pnl'] for t in trades if t['pnl'] < 0))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf') if gross_profit > 0 else 0

        # Max drawdown
        equity_array = np.array(equity_curve)
        running_max = np.maximum.accumulate(equity_array)
        drawdown = (equity_array - running_max) / running_max
        max_drawdown = np.min(drawdown) * 100

        # Sharpe ratio (simplified)
        returns = np.diff(equity_array) / equity_array[:-1]
        if np.std(returns) == 0:
            sharpe_ratio = 0
        else:
            sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252) if len(returns) > 0 else 0

        return {
            'total_return_pct': ((equity_curve[-1] - initial_capital) / initial_capital) * 100,
            'win_rate': win_rate,
            'max_drawdown_pct': max_drawdown,
            'profit_factor': profit_factor,
            'sharpe_ratio': sharpe_ratio,
            'trades': len(trades),
        }
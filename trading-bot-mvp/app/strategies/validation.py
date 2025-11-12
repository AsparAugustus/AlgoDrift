"""Strategy validation module for testing and validating AI-generated strategies"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
import logging
import ast
import inspect
import sys
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr

from app.data.fetcher import DataFetcher

logger = logging.getLogger(__name__)

class StrategyValidator:
    """Validates AI-generated strategies before backtesting"""

    def __init__(self):
        self.fetcher = DataFetcher()

    def validate_strategy_code(self, code: str) -> Tuple[bool, str]:
        """
        Validate the basic syntax and structure of a strategy code

        Args:
            code: The Python code string for the strategy

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            logger.debug("Starting syntax validation for strategy code...")
            
            # Check syntax first
            parsed_ast = ast.parse(code)
            logger.debug("Syntax parsing successful")

            # Try to compile the code
            compiled_code = compile(code, '<string>', 'exec')
            logger.debug("Code compilation successful")

            # Execute in a restricted namespace to identify the strategy function/class
            namespace = {}
            exec(compiled_code, namespace)
            logger.debug(f"Executed code, found {len(namespace)} items: {list(namespace.keys())}")

            # Look for a function that checks signals
            signal_function = None
            for name, obj in namespace.items():
                logger.debug(f"Checking item: {name}, type: {type(obj)}, callable: {callable(obj)}")
                if callable(obj) and hasattr(obj, '__code__'):
                    # Check if it might be the signal function based on parameters or usage patterns
                    if name.lower() in ['check_signal', 'checksignal', 'signal', 'get_signal', 'getsignal']:
                        logger.debug(f"Found potential signal function by name: {name}")
                        signal_function = obj
                        break

            # If no signal function found by name, look for any function with proper parameter
            if not signal_function:
                logger.debug("No signal function found by name, checking for functions with df parameter...")
                for name, obj in namespace.items():
                    if callable(obj) and hasattr(obj, '__code__'):
                        if inspect.isfunction(obj) or inspect.ismethod(obj):
                            # Check if function accepts a pandas DataFrame
                            try:
                                sig = inspect.signature(obj)
                                params = list(sig.parameters.keys())
                                logger.debug(f"Function {name} has parameters: {params}")
                                if len(params) > 0 and params[0] in ['df', 'data', 'ohlc', 'ohlcv']:
                                    logger.debug(f"Found function with valid DataFrame parameter: {name}")
                                    signal_function = obj
                                    break
                            except Exception as e:
                                logger.debug(f"Could not inspect signature for {name}: {e}")

            # If no signal function found, look for a class with the required methods
            if not signal_function:
                logger.debug("No function found, checking for strategy classes...")
                strategy_class = None
                for name, obj in namespace.items():
                    logger.debug(f"Checking class: {name}, type: {type(obj)}")
                    if isinstance(obj, type):
                        # Check if the class has at least the check_signal method
                        # For AI-generated strategies, check_signal is the core method
                        logger.debug(f"Found class {name}, checking for check_signal method...")
                        if hasattr(obj, 'check_signal') and callable(getattr(obj, 'check_signal', None)):
                            logger.debug(f"Found class with check_signal method: {name}")
                            strategy_class = obj
                            break

                if not strategy_class:
                    error_msg = f"No signal function or strategy class found in strategy code. Available items: {list(namespace.keys())}"
                    logger.error(error_msg)
                    return False, error_msg

            logger.debug("Syntax validation passed")
            return True, "Syntax validation passed"

        except SyntaxError as e:
            error_msg = f"Syntax error: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            error_msg = f"Code validation error: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

    def validate_strategy_execution(self, code: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Validate that the strategy can execute without errors on sample data

        Args:
            code: The Python code string for the strategy

        Returns:
            Tuple of (is_valid, error_message, additional_info)
        """
        try:
            logger.debug("Starting execution validation...")
            
            # Fetch a small sample of OHLCV data for testing
            sample_data = self.fetcher.get_ohlcv(
                symbol='BTC/USDT',
                timeframe='1h',
                limit=50  # Small sample for quick validation
            )

            if sample_data.empty:
                logger.warning("Could not fetch sample data for validation")
                return False, "Could not fetch sample data for validation", {}

            # Add more data points if needed for indicators
            if len(sample_data) < 20:
                sample_data = self.fetcher.get_ohlcv(
                    symbol='BTC/USDT',
                    timeframe='1h',
                    limit=100
                )

            if sample_data.empty:
                logger.warning("Could not fetch sufficient sample data for validation")
                return False, "Could not fetch sufficient sample data for validation", {}

            logger.debug(f"Obtained sample data with {len(sample_data)} rows")
            
            # Execute the strategy code in a namespace
            namespace = {}
            exec(code, namespace)
            logger.debug(f"Executed execution validation code, found {len(namespace)} items")

            # Find the signal function or strategy class
            signal_function = None
            strategy_class = None

            # Look for a function first
            for name, obj in namespace.items():
                logger.debug(f"Execution validation - checking function: {name}, type: {type(obj)}")
                if callable(obj) and (inspect.isfunction(obj) or inspect.ismethod(obj)):
                    # Check if function signature accepts DataFrame
                    try:
                        sig = inspect.signature(obj)
                        params = list(sig.parameters.keys())
                        logger.debug(f"Function {name} has parameters: {params}")
                        if len(params) > 0 and params[0] in ['df', 'data', 'ohlc', 'ohlcv']:
                            signal_function = obj
                            logger.debug(f"Found valid function for execution validation: {name}")
                            break
                    except Exception as e:
                        logger.debug(f"Could not inspect signature for function {name}: {e}")
                        # If signature inspection fails, check if it's a simple function
                        # This maintains compatibility with basic test functions
                        # but we still need to handle execution validation carefully
                        signal_function = obj
                        logger.debug(f"Using function {name} without signature inspection")
                        break

            # If no function found, look for a class with check_signal method
            if not signal_function:
                logger.debug("No function found, checking for strategy classes in execution validation...")
                for name, obj in namespace.items():
                    logger.debug(f"Execution validation - checking class: {name}, type: {type(obj)}")
                    if isinstance(obj, type) and hasattr(obj, 'check_signal') and name != 'BaseStrategy':
                        # Skip BaseStrategy class which is abstract, only check concrete strategy classes
                        # Check if the class has a check_signal method
                        check_signal_method = getattr(obj, 'check_signal', None)
                        if callable(check_signal_method):
                            try:
                                sig = inspect.signature(check_signal_method)
                                params = list(sig.parameters.values())  # Get Parameter objects instead of just names
                                # For an unbound method, the first param is 'self', second should be the df parameter
                                if len(params) >= 2:
                                    # Check the name of the second parameter (first after 'self')
                                    second_param = params[1]  # This is the first parameter after 'self'
                                    if second_param.name in ['df', 'data', 'ohlc', 'ohlcv']:
                                        strategy_class = obj
                                        logger.debug(f"Found valid class for execution validation: {name}")
                                        break
                            except Exception as e:
                                logger.debug(f"Could not inspect method signature for class {name}: {e}")
                                continue

            if not signal_function and not strategy_class:
                error_msg = "No valid signal function or strategy class found that accepts DataFrame. Available items: " + str(list(namespace.keys()))
                logger.error(error_msg)
                return False, error_msg, {}

            # Test with sample data
            # Capture any output or errors during execution
            stdout_capture = StringIO()
            stderr_capture = StringIO()

            logger.debug("Executing strategy with sample data...")
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                # Test with function or instantiated class
                if signal_function:
                    # Test with a function
                    logger.debug("Testing with function...")
                    result = signal_function(sample_data)
                    logger.debug(f"Function execution result: {result}")
                else:
                    # Test with strategy class - instantiate it and call the method
                    logger.debug("Testing with strategy class...")
                    strategy_instance = strategy_class()  # Using default initialization
                    result = strategy_instance.check_signal(sample_data)
                    logger.debug(f"Class execution result: {result}")

                # Validate result type
                if result not in [None, 'BUY', 'SHORT', 'SELL', 'HOLD']:
                    error_msg = f"Invalid return value: {result}. Expected 'BUY', 'SHORT', None, 'SELL', or 'HOLD'"
                    logger.error(error_msg)
                    return False, error_msg, {'return_value': str(result)}

            # Check for any errors captured in stderr
            stderr_output = stderr_capture.getvalue()
            if stderr_output:
                error_msg = f"Execution produced errors: {stderr_output}"
                logger.error(error_msg)
                return False, error_msg, {}

            # Check if the function ran without issues
            stdout_output = stdout_capture.getvalue()
            logger.debug(f"Execution validation completed successfully. Result: {result}, Output: {stdout_output}")

            return True, "Execution validation passed", {
                'return_value': result,
                'output': stdout_output
            }

        except ImportError as e:
            error_msg = f"Import error: {str(e)}. Strategy may use invalid imports."
            logger.error(error_msg)
            return False, error_msg, {}
        except Exception as e:
            error_msg = f"Execution error: {str(e)}"
            logger.error(error_msg)
            logger.debug(f"Full exception: {repr(e)}")
            return False, error_msg, {}

    def full_validation(self, code: str) -> Dict[str, Any]:
        """
        Perform full validation of a strategy

        Args:
            code: The Python code string for the strategy

        Returns:
            Dictionary with validation results
        """
        logger.info("Starting full validation process for strategy code")
        results = {
            'syntax_valid': False,
            'execution_valid': False,
            'overall_valid': False,
            'syntax_error': None,
            'execution_error': None,
            'execution_info': None
        }

        # Validate syntax first
        logger.debug("Calling syntax validation...")
        syntax_valid, syntax_msg = self.validate_strategy_code(code)
        results['syntax_valid'] = syntax_valid
        results['syntax_error'] = syntax_msg

        logger.debug(f"Syntax validation result: valid={syntax_valid}, message='{syntax_msg}'")

        if not syntax_valid:
            logger.error(f"Strategy failed syntax validation: {syntax_msg}")
            logger.debug("Full validation terminating due to syntax failure")
            return results

        # If syntax is valid, proceed to execution validation
        logger.debug("Syntax passed, proceeding to execution validation...")
        exec_valid, exec_msg, exec_info = self.validate_strategy_execution(code)
        results['execution_valid'] = exec_valid
        results['execution_error'] = exec_msg
        results['execution_info'] = exec_info

        logger.debug(f"Execution validation result: valid={exec_valid}, message='{exec_msg}', info={exec_info}")

        # Overall validity is true only if both validations pass
        results['overall_valid'] = syntax_valid and exec_valid

        if results['overall_valid']:
            logger.info("Strategy validation passed successfully")
            logger.debug(f"Validation results: {results}")
        else:
            logger.warning(f"Strategy validation failed: syntax={syntax_valid}, execution={exec_valid}")
            logger.debug(f"Validation results: {results}")

        return results

def validate_strategy_code(code: str) -> Dict[str, Any]:
    """
    Convenience function to validate strategy code

    Args:
        code: Strategy code string to validate

    Returns:
        Dictionary with validation results
    """
    validator = StrategyValidator()
    return validator.full_validation(code)


def validate_strategy_comprehensive(code: str) -> Dict[str, Any]:
    """
    Comprehensive validation including multi-trade potential and robustness

    Args:
        code: Strategy code string to validate

    Returns:
        Dictionary with comprehensive validation results
    """
    from app.strategies.multi_trade_validator import validate_multi_trade_potential
    from app.strategies.robustness_validator import validate_strategy_robustness
    
    # Basic validation
    basic_result = validate_strategy_code(code)
    
    # Multi-trade potential validation
    multi_trade_result = validate_multi_trade_potential(code)
    
    # Robustness validation
    robustness_result = validate_strategy_robustness(code)
    
    # Combine results
    result = basic_result.copy()
    result['multi_trade_validation'] = multi_trade_result
    result['robustness_validation'] = robustness_result
    
    # Overall validity should consider basic validation, multi-trade potential, and robustness
    result['overall_valid'] = (
        basic_result['overall_valid'] and 
        multi_trade_result['is_valid'] and 
        robustness_result['is_robust']
    )
    
    return result
from app.strategies.validation import validate_strategy_comprehensive
from app.ai.gemini_client import GeminiClient
from typing import Dict, Any, Optional
import logging
import re

logger = logging.getLogger(__name__)

class StrategyValidatorService:
    """Service for manual strategy validation and debugging"""

    def __init__(self):
        self.gemini_client = GeminiClient()

    def validate_strategy_manually(self, code: str) -> Dict[str, Any]:
        """
        Perform manual validation of a strategy with detailed feedback

        Args:
            code: The strategy code to validate

        Returns:
            Dictionary with validation results and suggestions
        """
        results = {
            'is_valid': False,
            'issues': [],
            'suggestions': [],
            'validation_result': None,
            'gemini_analysis': None
        }

        # Perform standard validation
        validation_result = validate_strategy_comprehensive(code)
        results['validation_result'] = validation_result

        # Check for common issues and add them to issues list
        issues = []
        suggestions = []

        # Check for missing imports
        if 'import pandas as pd' not in code:
            issues.append("Missing pandas import")
            suggestions.append("Add 'import pandas as pd' at the beginning of the code")

        if 'import numpy as np' not in code:
            issues.append("Missing numpy import")
            suggestions.append("Add 'import numpy as np' at the beginning of the code")

        # Check for missing params attribute
        if 'self.params' not in code:
            issues.append("Missing params attribute")
            suggestions.append("Ensure the strategy class initializes a self.params dictionary")

        # Check for required methods
        if 'def check_signal' not in code:
            issues.append("Missing check_signal method")
            suggestions.append("Add a check_signal method that accepts a DataFrame and returns BUY/SELL/None")

        if 'def get_position_size' not in code:
            issues.append("Missing get_position_size method")
            suggestions.append("Add a get_position_size method that returns a position size")

        if 'def calculate_stops_and_targets' not in code:
            issues.append("Missing calculate_stops_and_targets method")
            suggestions.append("Add a calculate_stops_and_targets method for proper backtesting")

        # Check for correct return values in check_signal
        if 'def check_signal' in code:
            # Check if the code contains incorrect return values
            if "'long'" in code or '"long"' in code:
                issues.append("check_signal method returns 'long' instead of 'BUY'")
                suggestions.append("Change return values from 'long' to 'BUY' and 'short' to 'SELL'")
            if "'short'" in code or '"short"' in code:
                issues.append("check_signal method returns 'short' instead of 'SELL'")
                suggestions.append("Change return values from 'long' to 'BUY' and 'short' to 'SELL'")

        # Check for problems related to signal-based exits and position management (RSI fix and general strategy issues)
        if 'def check_signal' in code:
            # Check if strategy might generate infrequent signals (like RSI-based strategies)
            has_rsi = any(indicator in code.lower() for indicator in ['rsi', 'relative strength index'])
            has_bollinger = 'bollinger' in code.lower()
            has_macd = 'macd' in code.lower()
            has_oversold_overbought = any(pattern in code.lower() for pattern in ['oversold', 'overbought', '> 70', '< 30', 'crossunder', 'crossover'])
            
            if has_rsi or has_bollinger or has_macd or has_oversold_overbought:
                issues.append("Strategy may generate infrequent signals (like RSI-based strategies) - ensure backtesting engine handles signal-based exits properly")
                suggestions.append("The backtesting engine should consider opposite signals for position exit, not just SL/TP")

            # Additional checks for general position management issues
            # Check for potential single-trade issues (not enough exit conditions)
            has_exit_logic = any(pattern in code.lower() for pattern in ['stop_loss', 'take_profit', 'exit', 'close'])
            if not has_exit_logic:
                issues.append("No clear exit logic detected - strategy may not close positions properly")
                suggestions.append("Add proper exit conditions including stop-loss, take-profit, or opposite signal logic")

            # Check for position size calculations based on risk management
            has_risk_management = any(pattern in code.lower() for pattern in ['risk', 'atr', 'position', 'balance', 'percentage', 'percent', 'capital'])
            if not has_risk_management:
                issues.append("No apparent risk management in position sizing")
                suggestions.append("Consider implementing position sizing based on risk management principles")

        # Check if strategy has balanced entry and exit conditions
        signal_content = code.split('def check_signal')[1] if 'def check_signal' in code else ""
        if signal_content:
            buy_signals = signal_content.lower().count('buy')
            sell_signals = signal_content.lower().count('sell') + signal_content.lower().count('short')
            
            # Check if there's a potential imbalance in signals
            if buy_signals > 0 and sell_signals == 0:
                issues.append("Strategy may only generate BUY signals without corresponding SELL signals")
                suggestions.append("Ensure the strategy has proper exit conditions for BUY positions - every long signal should have a corresponding short/sell exit condition")
            elif sell_signals > 0 and buy_signals == 0:
                issues.append("Strategy may only generate SELL signals without corresponding BUY signals") 
                suggestions.append("Ensure the strategy has proper exit conditions for SELL positions - every short signal should have a corresponding long/buy exit condition")
            elif buy_signals > 0 and sell_signals > 0:
                # Both signals exist, check if they are appropriately balanced
                ratio = buy_signals / (buy_signals + sell_signals)
                if ratio > 0.9 or ratio < 0.1:  # More than 90% one type of signal
                    issues.append("Strategy has unbalanced signal generation (too many of one type)")
                    suggestions.append("Ensure the strategy has balanced BUY and SELL signal generation for proper position management")

        # Check for potential position management issues that could cause single trades
        has_position_tracking = any(pattern in code.lower() for pattern in ['position', 'pos', 'holding', 'hold'])
        has_time_exit = any(pattern in code.lower() for pattern in ['time', 'duration', 'bars held', 'exit after', 'max holding'])
        
        # Check if the strategy has multiple possible exit conditions
        exit_conditions = 0
        if 'stop_loss' in code or 'stoploss' in code.lower():
            exit_conditions += 1
        if 'take_profit' in code or 'takeprofit' in code.lower():
            exit_conditions += 1
        if 'sell' in code.lower() or 'short' in code.lower():
            exit_conditions += 1
        if has_time_exit:
            exit_conditions += 1
            
        if exit_conditions < 2:
            issues.append("Strategy might have limited exit conditions which can lead to only one trade being executed")
            suggestions.append("Implement multiple exit conditions (e.g. stop-loss, take-profit, or opposite signal exits)")

        # Check for proper exit logic implementation - every strategy should have explicit exit conditions
        if 'def check_signal' in code:
            # Look for explicit exit conditions in the signal function
            if 'sell' not in signal_content.lower() and 'short' not in signal_content.lower():
                issues.append("Strategy lacks explicit SELL/SHORT exit conditions")
                suggestions.append("Add explicit SELL/SHORT conditions to close long positions")
            if 'buy' not in signal_content.lower():
                issues.append("Strategy lacks explicit BUY exit conditions") 
                suggestions.append("Add explicit BUY conditions to close short positions")

        results['issues'] = issues
        results['suggestions'] = suggestions
        results['is_valid'] = validation_result['overall_valid'] and len(issues) == 0

        return results

    def fix_common_issues(self, code: str) -> str:
        """
        Attempt to fix common issues in strategy code

        Args:
            code: The original strategy code

        Returns:
            Fixed strategy code
        """
        lines = code.split('\n')
        fixed_lines = []

        # Check if imports are already present
        has_pandas_import = any('import pandas' in line for line in lines)
        has_numpy_import = any('import numpy' in line for line in lines)

        # Add missing imports at the beginning
        if not has_pandas_import:
            fixed_lines.append("import pandas as pd")
        if not has_numpy_import:
            fixed_lines.append("import numpy as np")

        # Add any other missing lines then the rest of the original code
        original_imports = {i for i, line in enumerate(lines) if line.startswith('import ') or 'from ' in line[:10]}

        # Add imports we already had
        for i, line in enumerate(lines):
            if i in original_imports:
                if line not in fixed_lines:  # Avoid duplicates
                    fixed_lines.append(line)

        # Add non-import lines
        for i, line in enumerate(lines):
            if i not in original_imports:
                fixed_lines.append(line)

        # Join the lines back together
        fixed_code = '\n'.join(fixed_lines)

        # Fix the return values in check_signal method
        # Replace 'long' with 'BUY' and 'short' with 'SELL'
        fixed_code = fixed_code.replace("'long'", "'BUY'").replace('"long"', '"BUY"')
        fixed_code = fixed_code.replace("'short'", "'SELL'").replace('"short"', '"SELL"')

        # Ensure the __init__ method initializes params if it doesn't already
        if 'self.params' not in fixed_code and 'class ' in fixed_code:
            # Find the __init__ method
            if 'def __init__' in fixed_code:
                # Check if params is initialized
                if 'self.params' not in fixed_code:
                    # Add params initialization to __init__ method
                    init_pattern = r'(def __init__\(self[^\)]*\):)'
                    init_match = re.search(init_pattern, fixed_code)
                    if init_match:
                        init_end_pos = fixed_code.find('\n', init_match.end())
                        # Find the end of the __init__ method by looking for next method or class
                        init_start_pos = init_match.start()

                        # Find where the __init__ method ends (next line with same or less indentation)
                        init_code = fixed_code[init_end_pos:]
                        lines_after_init = init_code.split('\n')

                        # Find the end of the __init__ method
                        end_of_init = 1
                        base_indent = len(lines_after_init[1]) - len(lines_after_init[1].lstrip()) if len(lines_after_init) > 1 else 0

                        for i, line in enumerate(lines_after_init[1:], 2):
                            if line.strip() == "":
                                continue
                            current_indent = len(line) - len(line.lstrip())
                            if current_indent <= base_indent and line.strip():
                                end_of_init = i
                                break

                        # Insert params initialization after the first line inside __init__
                        lines_list = fixed_code.split('\n')
                        init_line_num = fixed_code[:init_match.end()].count('\n')

                        # Insert the params initialization
                        lines_list.insert(init_line_num + 1, '        self.params = getattr(self, "params", {})')

                        fixed_code = '\n'.join(lines_list)
            else:
                # If no __init__ method exists, we'd need to add one, which is more complex
                # For now, let's just try a simple addition
                class_pattern = r'(class\s+\w+\s*:)'
                class_match = re.search(class_pattern, fixed_code)
                if class_match and 'class StrategyGen(' not in fixed_code:
                    # Find where the class definition ends (next significant line)
                    pos = class_match.end()
                    while pos < len(fixed_code) and fixed_code[pos] in [' ', '\t', '\n']:
                        pos += 1
                    insert_pos = pos

                    # Add __init__ method
                    init_code = '\n    def __init__(self):\n        self.params = {}\n'
                    fixed_code = fixed_code[:insert_pos] + init_code + fixed_code[insert_pos:]

        # Add missing methods if they don't exist
        if 'def calculate_stops_and_targets' not in fixed_code:
            # Add the method before the class ends
            fixed_code += """

    def calculate_stops_and_targets(self, entry_price: float, atr: float, is_long: bool = True):
        \"\"\"Calculate stop loss and take profit levels\"\"\"
        stop_distance = atr * 2.0  # Default: 2x ATR for stop
        tp_distance = atr * 3.0    # Default: 3x ATR for take profit

        if is_long:
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:  # Short position
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance

        return stop_loss, take_profit
"""

        # Add proper exit conditions if they're missing from check_signal method
        if 'def check_signal' in fixed_code:
            # Use the specialized exit condition fixer
            from app.strategies.exit_condition_fixer import fix_strategy_exit_logic
            fixed_code = fix_strategy_exit_logic(fixed_code)

        return fixed_code

    def analyze_with_gemini(self, original_code: str, issues: list) -> Optional[str]:
        """
        Use Gemini to provide analysis and suggestions for fixing issues

        Args:
            original_code: The original strategy code
            issues: List of identified issues

        Returns:
            Gemini's analysis and suggestions, or None if Gemini call fails
        """
        if not issues:
            return "No issues detected. The strategy looks good!"

        prompt = f"""
Please analyze this trading strategy code and the issues identified. Provide suggestions to fix the problems.

Original code:
{original_code}

Identified issues:
{', '.join(issues)}

Provide a corrected version of the code with explanations of what was wrong and how it was fixed.
"""

        try:
            gemini_client = self.gemini_client
            response = gemini_client.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error getting Gemini analysis: {e}")
            return None
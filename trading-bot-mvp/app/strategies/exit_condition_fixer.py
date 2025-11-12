"""
Module for fixing common strategy issues, especially related to exit conditions
"""
import re
import logging

logger = logging.getLogger(__name__)

def fix_strategy_exit_logic(code: str) -> str:
    """
    Fix strategy code to ensure proper exit conditions exist
    """
    lines = code.split('\n')
    updated_lines = []
    
    # Track if we need to add exit conditions
    check_signal_found = False
    has_buy_condition = False
    has_sell_condition = False
    in_check_signal_method = False
    check_signal_method_start = -1
    check_signal_method_end = -1
    
    # Find the check_signal method and analyze its content
    for i, line in enumerate(lines):
        if 'def check_signal' in line and not check_signal_found:
            check_signal_found = True
            check_signal_method_start = i
            in_check_signal_method = True
            # Look for buy/sell conditions in this method
            continue

        if in_check_signal_method:
            stripped_line = line.strip().lower()
            
            # Check for buy or sell conditions in the method
            if 'buy' in stripped_line:
                has_buy_condition = True
            if any(word in stripped_line for word in ['sell', 'short']):
                has_sell_condition = True
            
            # Determine where the method ends (based on indentation)
            if line.strip() == "" or line.strip().startswith('#'):
                continue  # Skip empty lines and comments
                
            # Check indentation to see if we're still in the method
            current_indent = len(line) - len(line.lstrip())
            base_indent = len(lines[check_signal_method_start]) - len(lines[check_signal_method_start].lstrip()) if check_signal_method_start < len(lines) else 0
            
            # If current indentation is less than or equal to the function definition's indentation, 
            # we're out of the method (unless it's just a continuation of a multi-line condition)
            if current_indent <= base_indent and line.strip() and not line.strip().endswith('\\'):
                check_signal_method_end = i
                in_check_signal_method = False
        
        updated_lines.append(line)
    
    # If method continues to the end of file
    if in_check_signal_method:
        check_signal_method_end = len(lines)
    
    # If there's a buy condition but no sell condition, add one
    if has_buy_condition and not has_sell_condition:
        logger.info("Adding SELL exit conditions to strategy")
        # Add RSI sell condition if RSI is used
        if 'rsi' in code.lower():
            # Look for the RSI calculation logic to add the corresponding sell condition
            return _add_rsi_sell_condition(lines, check_signal_method_start, check_signal_method_end)
    
    return '\n'.join(updated_lines)


def _add_rsi_sell_condition(lines, method_start, method_end):
    """
    Add RSI sell condition to the check_signal method
    """
    # Look for RSI calculation and oversold condition (buy)
    # Then add corresponding overbought condition (sell)
    
    for i in range(method_start, method_end):
        line = lines[i]
        # If we find an RSI oversold condition for buying
        if ('rsi' in line.lower() and ('<' in line or '<=' in line) and 
            any(oversold in line for oversold in ['30', '20', '25', '35'])):
            
            # Check if there's already a buy condition on the same line or nearby
            if 'buy' in line.lower() or any('buy' in next_line.lower() 
                                           for next_line in lines[i:i+3]):
                
                # Add a corresponding sell condition for overbought RSI
                # Find an appropriate place to insert the sell condition
                insertion_point = i
                
                # Check if we need to add the sell condition right after the buy condition
                new_lines = []
                for j, original_line in enumerate(lines):
                    new_lines.append(original_line)
                    if j == insertion_point:
                        # Add the sell condition (based on the pattern of the buy condition)
                        indent = len(original_line) - len(original_line.lstrip())
                        sell_line = original_line.replace('<', '>=').replace('buy', 'sell')
                        if 'buy' in sell_line.lower():
                            # More specific replacement for RSI
                            sell_line = ' ' * indent + '# Exit long position when RSI is overbought\n'
                            sell_line += ' ' * indent + 'if rsi_condition and rsi_value >= 70:  # or appropriate overbought level\n'
                            sell_line += ' ' * indent + '    return "SELL"\n'
                        new_lines.append(sell_line)
                
                return new_lines
    
    # If we couldn't find a specific place, just add a general sell condition
    new_lines = []
    added_sell_condition = False
    
    for i, line in enumerate(lines):
        new_lines.append(line)
        
        if not added_sell_condition and 'def check_signal' in line:
            # Find the first substantial line within the method to add the condition
            for j in range(i+1, len(lines)):
                check_line = lines[j]
                if len(check_line.strip()) > 0 and not check_line.strip().startswith('#'):
                    # Add a comment and sell condition after the first meaningful line
                    indent = len(check_line) - len(check_line.lstrip())
                    new_lines.insert(j+1, check_line[:indent] + '# Add sell/exit conditions here\n')
                    new_lines.insert(j+2, check_line[:indent] + '# Example: When conditions indicate exit from long position\n')
                    new_lines.insert(j+3, check_line[:indent] + '# if exit_condition:\n')
                    new_lines.insert(j+4, check_line[:indent] + '#     return "SELL"\n')
                    added_sell_condition = True
                    break
    
    return new_lines
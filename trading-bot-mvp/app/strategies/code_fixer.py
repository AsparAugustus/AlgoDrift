"""
Module to fix common issues in AI-generated strategy code
"""
import re
import logging

logger = logging.getLogger(__name__)

def fix_strategy_code(code: str) -> str:
    """
    Fix common issues in AI-generated strategy code
    """
    # Fix the specific issue where check_signal logic is in __init__ method
    code = _fix_check_signal_in_init(code)
    
    # Ensure all required methods are present
    code = _ensure_required_methods(code)
    
    return code

def _fix_check_signal_in_init(code: str) -> str:
    """
    Targeted fix for when check_signal logic is embedded in __init__ method
    """
    # Pattern: __init__ method that has a docstring about signals followed by logic using 'df'
    # This is the most common problem with AI generation
    
    # Find __init__ method and see if it contains check_signal logic
    init_pattern = r'(def __init__\([^{]*?\)\s*:)((?:\s+.*?)*?)(\s+"""\s*[\s\S]*?(?:signal|buy|sell|rsi)[\s\S]*?""")((?:\s+.*?)*?)(\s+.*?df\.|\s+if.*?df|\s+return.*?["\'])'
    
    # More specific pattern to match our exact issue
    pattern = r'(def __init__\s*\([^)]*\)\s*:\s*\n(?:\s+self\.\w+\s*=\s*[^#\n]*(?:\s*#[^\n]*)?\n)*)\s*(""")[\s\S]*?(?:signal|buy|sell|rsi)[\s\S]*?"""\s*\n(\s+.*?df\.)'
    
    # Let's build a more precise pattern to match our exact case
    # Find the exact point where check_signal content starts in __init__
    modified = False
    
    # Look for this specific pattern: docstring in __init__ with signal/RSI terms followed by df-dependent logic
    while re.search(r'def __init__[^{]*?:\s*\n(?:\s+.*?\n)*?\s*"""\s*[\s\S]*?(?:signal|buy|sell|rsi)[\s\S]*?"""\s*\n\s+', code):
        # Find the exact location of the misplaced content
        # Match __init__ method, then variable assignments, then docstring with signal terms, then logic
        pattern = r'(def __init__\s*\([^)]*\)\s*:\s*\n(?:\s+.*?=\s.*?\n\s*)*)(\s*"""\s*[\s\S]*?(?:signal|buy|sell|rsi)[\s\S]*?"""\s*\n\s*.*?df[.\[])'
        match = re.search(pattern, code, re.MULTILINE)
        
        if match:
            init_start = match.group(1)
            misplaced_content = match.group(2)
            
            # Find the full block of misplaced content (all indented lines after the docstring)
            content_match = re.search(r'(\s*"""\s*[\s\S]*?(?:signal|buy|sell|rsi)[\s\S]*?"""\s*\n(?:\s+.*?\n\s*)*)', code[match.start():])
            
            if content_match:
                full_misplaced = content_match.group(1)
                
                # Remove the misplaced content from __init__
                code = code[:match.start()] + init_start + code[match.end():]
                
                # Add the check_signal method
                # Find the indentation level of the __init__ method
                init_line = re.search(r'def __init__[^{]*?:', init_start)
                if init_line:
                    # Find indentation of the __init__ method to match for check_signal
                    init_method_line = init_line.group(0)
                    full_init_block = re.search(r'^.*?def __init__.*?:', code, re.MULTILINE)
                    if full_init_block:
                        line_with_def = full_init_block.group(0)
                        indent = len(line_with_def) - len(line_with_def.lstrip())
                        method_indent = ' ' * indent
                        
                        # Create the check_signal method with proper indentation
                        check_signal_method = f'{method_indent}def check_signal(self, df: pd.DataFrame) -> str:\n'
                        
                        # Add the moved content with one more level of indentation
                        for line in full_misplaced.split('\n'):
                            if line.strip():
                                check_signal_method += f'{method_indent}    {line.lstrip()}\n'
                            elif line:  # Preserve empty lines with method indentation
                                check_signal_method += f'{method_indent}    \n'
                        
                        # Insert the check_signal method after the __init__ method
                        # Find end of the __init__ method by looking for the next less indented 'def' or end of class
                        init_end_pos = code.find('\n' + ' ' * indent + 'def ', match.end())
                        if init_end_pos == -1:  # If no more methods, find if there's a class end
                            class_end_pos = code.find('\n' + ' ' * (indent - 4) + 'def ', match.end()) if indent >= 4 else -1
                            if class_end_pos == -1:
                                init_end_pos = code.find('\nclass ', match.end())
                                if init_end_pos == -1:
                                    init_end_pos = len(code)
                            else:
                                init_end_pos = class_end_pos
                        if init_end_pos == -1:
                            init_end_pos = len(code)
                        
                        code = code[:init_end_pos] + check_signal_method + code[init_end_pos:]
                        
                        modified = True
                        break  # Process one at a time
    
    if not modified:
        # If the pattern wasn't found, check for the exact structure from the debug output
        # Sometimes the docstring and logic are structured differently
        # Let's try to find code that has docstring mentioning signals followed by logic that should be in check_signal
        if "Checks for a buy or sell signal" in code and "if 'close' in df.columns" in code and "def __init__" in code:
            lines = code.split('\n')
            new_lines = []
            i = 0
            processed = False
            
            while i < len(lines) and not processed:
                line = lines[i]
                new_lines.append(line)
                
                if 'def __init__' in line:
                    # Look for the pattern where after initialization assignments we have signal logic
                    init_indent = len(line) - len(line.lstrip())
                    j = i + 1
                    found_signal_docstring = False
                    start_collecting = -1
                    end_collecting = -1
                    
                    while j < len(lines):
                        curr_line = lines[j]
                        curr_indent = len(curr_line) - len(curr_line.lstrip()) if curr_line.strip() else 0
                        
                        # If we return to same or less indentation and encounter def, we're done with init
                        if curr_line.strip().startswith('def ') and 'def __init__' not in curr_line and curr_indent <= init_indent:
                            break
                            
                        # Look for signal-related docstring
                        if 'Checks for a buy or sell signal' in curr_line or ('signal' in curr_line.lower() and '"""' in curr_line):
                            found_signal_docstring = True
                            start_collecting = j
                        elif found_signal_docstring and 'df.' in curr_line or 'if ' in curr_line and 'df' in curr_line:
                            if start_collecting == -1:
                                start_collecting = j
                            # Continue collecting subsequent indented lines that are part of the same block
                            end_collecting = j
                            
                            # Look ahead to collect more lines that are part of this logic block
                            k = j + 1
                            while k < len(lines):
                                next_line = lines[k]
                                if not next_line.strip():
                                    end_collecting = k
                                    k += 1
                                    continue
                                next_indent = len(next_line) - len(next_line.lstrip())
                                if next_indent <= init_indent:
                                    break
                                end_collecting = k
                                k += 1
                            break
                        j += 1
                    
                    if start_collecting != -1 and end_collecting != -1:
                        # We found misplaced content - remove it from __init__ and add as check_signal method
                        # First, create the check_signal method
                        method_indent = ' ' * init_indent
                        check_signal_lines = [f'{method_indent}def check_signal(self, df: pd.DataFrame) -> str:']
                        
                        # Add the collected lines with proper indentation
                        for k in range(start_collecting, end_collecting + 1):
                            content_line = lines[k]
                            if content_line.strip():
                                check_signal_lines.append(f'{method_indent}    {content_line.lstrip()}')
                            else:
                                check_signal_lines.append(f'{method_indent}    ')
                        
                        # Remove the collected lines from the original
                        new_lines = new_lines[:len(new_lines) - (end_collecting - start_collecting + 1)]
                        
                        # Add the check_signal method after the remaining init code
                        # Find where init ends by looking for next method definition
                        init_end_idx = j  # This is where the next method or class element starts
                        
                        # Complete the new code
                        final_lines = new_lines + check_signal_lines + lines[init_end_idx:]
                        code = '\n'.join(final_lines)
                        processed = True
                        break
                
                i += 1
    
    return code

def _ensure_required_methods(code: str) -> str:
    """
    Ensure all required methods are present in the strategy
    """
    required_methods = ['check_signal', 'get_position_size', 'calculate_stops_and_targets']
    
    for method_name in required_methods:
        if f'def {method_name}(' not in code:
            logger.warning(f"Adding missing {method_name} method to strategy")
            
            if method_name == 'check_signal':
                # Add a basic check_signal method
                method_stub = """

    def check_signal(self, df: pd.DataFrame) -> str:
        \"\"\"Generate trading signals based on the strategy logic\"\"\"
        return None
"""
            elif method_name == 'get_position_size':
                # Add a basic get_position_size method
                method_stub = """

    def get_position_size(self, balance: float, atr: float, entry_price: float = None) -> float:
        \"\"\"Calculate position size based on risk management\"\"\"
        return min(balance * 0.01, balance / 10)  # Risk 1% of balance
"""
            elif method_name == 'calculate_stops_and_targets':
                # Add a basic calculate_stops_and_targets method
                method_stub = """

    def calculate_stops_and_targets(self, entry_price: float, atr: float, is_long: bool = True) -> tuple:
        \"\"\"Calculate stop loss and take profit levels\"\"\"
        stop_distance = atr * 2.0
        tp_distance = atr * 3.0
        
        if is_long:
            stop_loss = entry_price - stop_distance
            take_profit = entry_price + tp_distance
        else:
            stop_loss = entry_price + stop_distance
            take_profit = entry_price - tp_distance
            
        return stop_loss, take_profit
"""
            
            # Add the method to the class
            # Look for the end of the StrategyGen class
            class_pattern = r'(class\s+StrategyGen\s*[(:].*?:\s*\n(?:\s+.*?\n)*)'
            match = re.search(class_pattern, code)
            
            if match:
                # Find where the class ends (before the next class definition or end of file)
                class_content_start = match.start(1)
                class_content = match.group(1)
                
                # Find end of class methods
                end_pos = class_content_start + len(class_content)
                # Add after the last method in the class
                code = code[:end_pos] + method_stub + code[end_pos:]
            else:
                # If no class pattern found, append to end
                code += method_stub
    
    return code
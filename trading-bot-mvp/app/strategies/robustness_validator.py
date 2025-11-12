from typing import Dict, Any
import logging
import ast
import re

logger = logging.getLogger(__name__)

class RobustnessValidator:
    """
    Validates that strategies are robustly configured with proper defaults
    """
    
    def __init__(self):
        pass
    
    def validate_strategy_robustness(self, code: str) -> Dict[str, Any]:
        """
        Validates that a strategy has proper configurations for robust operation
        
        Args:
            code: The strategy code to validate
            
        Returns:
            Dictionary with validation results
        """
        results = {
            'is_robust': True,
            'issues': [],
            'suggestions': [],
            'configurations': {}
        }
        
        # Check for default timeframe
        if 'timeframe' in code:
            results['configurations']['has_timeframe'] = True
        else:
            results['configurations']['has_timeframe'] = False
            results['issues'].append("Strategy does not specify a timeframe")
            results['suggestions'].append("Add a default timeframe parameter (e.g., '15m')")

        # Check for exchange specification
        if any(exchange in code.lower() for exchange in ['hyperliquid', 'mexc', 'binance', 'exchange']):
            results['configurations']['has_exchange'] = True
        else:
            results['configurations']['has_exchange'] = False
            results['issues'].append("Strategy does not specify a data exchange")
            results['suggestions'].append("Specify the exchange to use (preferably Hyperliquid)")
        
        # Check for default parameters initialization
        has_params_init = any([
            'params =' in code,
            'self.params' in code,
            '__init__' in code and 'params' in code
        ])
        
        if not has_params_init:
            results['issues'].append("Strategy does not initialize params dictionary")
            results['suggestions'].append("Initialize a params dictionary in __init__ method")
        
        # Check for proper method signatures
        required_methods = ['check_signal', 'get_position_size', 'calculate_stops_and_targets']
        for method in required_methods:
            if f'def {method}' not in code:
                results['issues'].append(f"Missing required method: {method}")
                results['suggestions'].append(f"Add method {method}")
        
        # Check for default values in case strategies are missing configurations
        if not results['configurations'].get('has_timeframe', False):
            results['is_robust'] = False
        
        if not results['configurations'].get('has_exchange', False):
            results['is_robust'] = False
            
        if len(results['issues']) > 0:
            results['is_robust'] = False

        return results
    
    def enforce_robust_defaults(self, code: str) -> str:
        """
        Enforces robust defaults on strategy code
        
        Args:
            code: The strategy code to update
            
        Returns:
            Updated code with robust defaults
        """
        lines = code.split('\n')
        updated_lines = []
        
        # Track if we've added default parameters
        params_added = False
        
        for i, line in enumerate(lines):
            updated_lines.append(line)
            
            # After the __init__ method definition, ensure params are initialized with defaults
            if 'def __init__' in line and not params_added:
                # Look ahead to see if params are initialized in the next few lines
                found_params = False
                for j in range(i+1, min(i+10, len(lines))):
                    if 'params' in lines[j] and ('=' in lines[j] or 'dict' in lines[j]):
                        found_params = True
                        # Check if timeframe and exchange are set
                        if "'timeframe'" not in lines[j] and '"timeframe"' not in lines[j]:
                            # Modify this line to include defaults
                            if '=' in lines[j] and '{' in lines[j] and '}' in lines[j]:
                                # Simple case: params = {} - add defaults
                                updated_lines[j] = lines[j].replace('{', "{'timeframe': '15m', 'exchange': 'Hyperliquid', ")
                            elif '=' in lines[j] and '{' in lines[j] and '}' not in lines[j].strip():
                                # Multi-line dict: add defaults in the next line before closing brace
                                # We'll handle this when we find the closing brace
                                pass
                        break
                
                if not found_params:
                    # Add params initialization with defaults after the method signature
                    # Find the next non-indented line after method definition
                    indent_level = len(line) - len(line.lstrip())
                    for j in range(i+1, len(lines)):
                        check_line = lines[j]
                        if len(check_line.strip()) > 0:  # Skip empty lines
                            current_indent = len(check_line) - len(check_line.lstrip())
                            if current_indent <= indent_level:
                                # Insert params initialization before this line
                                params_line = ' ' * (indent_level + 4) + "self.params = {'timeframe': '15m', 'exchange': 'Hyperliquid'}"
                                updated_lines.insert(j, params_line)
                                break
                    else:
                        # If we reach the end, add at the end of the method
                        params_line = ' ' * (indent_level + 4) + "self.params = {'timeframe': '15m', 'exchange': 'Hyperliquid'}"
                        updated_lines.append(params_line)

                params_added = True

        # Join the lines back together
        updated_code = '\n'.join(updated_lines)
        
        # Additional fix: Ensure that if params exist but don't have defaults, we add them
        if 'self.params' in updated_code:
            # Check if we need to add defaults to an existing params dict
            import re
            # Pattern to match params initialization followed by a dictionary
            param_pattern = r'(self\.params\s*=\s*\{)([^\}]*)(\})'
            
            def add_defaults(match):
                prefix, content, suffix = match.group(1), match.group(2), match.group(3)
                # Check if timeframe and exchange are already in the content
                has_timeframe = "'timeframe'" in content or '"timeframe"' in content
                has_exchange = "'exchange'" in content or '"exchange"' in content
                
                additions = []
                if not has_timeframe:
                    additions.append("'timeframe': '15m'")
                if not has_exchange:
                    additions.append("'exchange': 'Hyperliquid'")
                
                if additions:
                    # Add the defaults
                    if content.strip() and not content.strip().endswith(','):
                        content += ', '
                    content += ', '.join(additions)
                
                return prefix + content + suffix
            
            updated_code = re.sub(param_pattern, add_defaults, updated_code)
        
        return updated_code


def validate_strategy_robustness(code: str) -> Dict[str, Any]:
    """
    Convenience function to validate strategy robustness
    
    Args:
        code: The strategy code to validate
        
    Returns:
        Dictionary with validation results
    """
    validator = RobustnessValidator()
    return validator.validate_strategy_robustness(code)


def enforce_robust_defaults(code: str) -> str:
    """
    Convenience function to enforce robust defaults on strategy code
    
    Args:
        code: The strategy code to update
        
    Returns:
        Updated code with robust defaults
    """
    validator = RobustnessValidator()
    return validator.enforce_robust_defaults(code)
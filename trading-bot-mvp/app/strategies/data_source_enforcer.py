from typing import Dict, Any
import re
import logging
from app.hyperliquid.api import HyperliquidAPI
from app.data.fetcher import DataFetcher
from app.config import Config

logger = logging.getLogger(__name__)

class DataSourceEnforcer:
    """
    Enforces that all strategies use Hyperliquid as the primary data source
    """
    
    def __init__(self, testnet: bool = True):
        self.testnet = testnet
        self.hyperliquid_api = HyperliquidAPI(
            account_address=Config.HYPERLIQUID_ACCOUNT_ADDRESS or Config.HYPE_TESTNET_ACCOUNT_ADDRESS,
            private_key=Config.HYPERLIQUID_PRIVATE_KEY or Config.HYPE_TESTNET_PRIVATE_KEY,
            testnet=testnet
        )
    
    def enforce_hyperliquid_source(self, strategy_code: str) -> str:
        """
        Modify the strategy code to enforce Hyperliquid as the data source
        """
        # Check if the strategy already has proper exchange specification
        if 'hyperliquid' in strategy_code.lower():
            logger.info("Strategy already specifies Hyperliquid as data source")
            return strategy_code
        
        # Check if the strategy has any exchange specification
        exchange_patterns = [
            'mexc',
            'binance',
            'bybit',
            'kucoin',
            'exchange'
        ]
        
        has_exchange = any(pattern in strategy_code.lower() for pattern in exchange_patterns)
        
        # If no exchange specified, or if it's not Hyperliquid, add Hyperliquid as default
        if not has_exchange:
            logger.info("Adding Hyperliquid as default exchange to the strategy")
            
            # Find the __init__ method and add exchange parameter
            init_pattern = r'(def __init__\(self[^\)]*\):)'
            init_match = re.search(init_pattern, strategy_code)
            
            if init_match:
                # Add hyperliquid to params in __init__ method
                init_end_pos = strategy_code.find('\n', init_match.end())
                
                # Find the end of the __init__ method by looking for next method or class
                init_code = strategy_code[init_end_pos:]
                lines_after_init = init_code.split('\n')
                
                # Find where the __init__ method ends (next line with same or less indentation)
                end_of_init = 1
                base_indent = len(lines_after_init[1]) - len(lines_after_init[1].lstrip()) if len(lines_after_init) > 1 else 0

                for i, line in enumerate(lines_after_init[1:], 2):
                    if line.strip() == "":
                        continue
                    current_indent = len(line) - len(line.lstrip())
                    if current_indent <= base_indent and line.strip():
                        end_of_init = i
                        break

                # Insert params initialization with Hyperliquid as default
                lines_list = strategy_code.split('\n')
                init_line_num = strategy_code[:init_match.end()].count('\n')
                
                # Add hyperliquid to params if not already included
                if 'self.params' in strategy_code:
                    # Find where params are set and add exchange info
                    lines_to_check = lines_list[init_line_num:]
                    for i, line in enumerate(lines_to_check):
                        if 'params' in line and '=' in line and '{' in line:
                            # Extract the line with params initialization
                            param_line_idx = init_line_num + i
                            if "'exchange'" not in lines_list[param_line_idx] and '"exchange"' not in lines_list[param_line_idx]:
                                # Add exchange to existing params dict
                                param_line = lines_list[param_line_idx]
                                if '}' in param_line and param_line.rindex('}') == len(param_line) - 1:
                                    # Add exchange param before the closing brace
                                    if param_line.count("'") > 0 or param_line.count('"') > 0:
                                        # Check if there's content inside the {}
                                        if param_line.strip() not in ["{'", '{', "self.params = {", "params = {", "self.params = {'", "params = {'"]:
                                            lines_list[param_line_idx] = param_line.replace('}', ", 'exchange': 'Hyperliquid'}")
                                        else:
                                            lines_list[param_line_idx] = param_line.replace('{', "{'exchange': 'Hyperliquid', ")
                                    else:
                                        lines_list[param_line_idx] = param_line.replace('{', "{'exchange': 'Hyperliquid', ")
                            break
                else:
                    # If no params, add params initialization with exchange
                    lines_list.insert(init_line_num + 1, '        self.params = {"exchange": "Hyperliquid"}')
                
                strategy_code = '\n'.join(lines_list)
        
        # Add a comment about using Hyperliquid
        if '# Data source: Hyperliquid' not in strategy_code:
            strategy_code = '# Data source: Hyperliquid\n' + strategy_code
        
        # Add a method to fetch data from Hyperliquid if not present
        if 'fetch_data' not in strategy_code and 'get_ohlcv' not in strategy_code:
            # Add a default OHLCV fetching method at the end of the class
            fetch_method = """

    def fetch_data(self, symbol: str, timeframe: str = '15m', limit: int = 100):
        \"\"\"Fetch OHLCV data from Hyperliquid\"\"\"
        try:
            df = self.hyperliquid_api.fetch_ohlcv(symbol, timeframe, limit)
            return df
        except Exception as e:
            logger.error(f"Error fetching data from Hyperliquid: {e}")
            # Fallback to using the passed-in dataframe if available
            return None
"""
            strategy_code += fetch_method

        return strategy_code

def enforce_hyperliquid_source(strategy_code: str, testnet: bool = True) -> str:
    """
    Convenience function to enforce Hyperliquid as the data source
    
    Args:
        strategy_code: The strategy code to modify
        testnet: Whether to use Hyperliquid testnet
        
    Returns:
        Modified strategy code with Hyperliquid as data source
    """
    enforcer = DataSourceEnforcer(testnet)
    return enforcer.enforce_hyperliquid_source(strategy_code)
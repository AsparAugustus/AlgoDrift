"""
Check the full generated code to see what's missing
"""
from app.ai.strategy_generator import StrategyGenerator
import re

def check_full_code():
    print("Checking full generated code...")
    
    generator = StrategyGenerator()
    description = "Create an RSI strategy that buys when RSI is below 30 and sells when above 70"
    
    try:
        strategy_info = generator.generate_strategy(description)
        code = strategy_info['code']
        
        print("FULL GENERATED CODE:")
        print("=" * 60)
        print(code)
        print("=" * 60)
        
        # Check for required methods
        has_check_signal = 'def check_signal' in code
        has_get_position_size = 'def get_position_size' in code
        has_calculate_stops = 'def calculate_stops_and_targets' in code
        
        print(f"\nRequired methods check:")
        print(f"Has check_signal: {has_check_signal}")
        print(f"Has get_position_size: {has_get_position_size}")
        print(f"Has calculate_stops_and_targets: {has_calculate_stops}")
        
        if not has_check_signal:
            print("\nCRITICAL: The generated code is missing the check_signal method!")
            print("This is the root cause of the validation failure.")
            
        # Also check if RSI is properly implemented
        has_rsi_calculation = 'rsi' in code.lower()
        has_buy_condition = 'buy' in code.lower()
        has_sell_condition = 'sell' in code.lower()
        
        print(f"\nRSI implementation check:")
        print(f"Has RSI calculation: {has_rsi_calculation}")
        print(f"Has BUY condition: {has_buy_condition}")
        print(f"Has SELL condition: {has_sell_condition}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_full_code()
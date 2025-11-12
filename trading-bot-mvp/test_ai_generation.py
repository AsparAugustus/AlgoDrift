"""
Test the AI strategy generation to see what it actually produces
"""
from app.ai.strategy_generator import StrategyGenerator

def test_ai_generation():
    print("Testing AI strategy generation...")
    
    generator = StrategyGenerator()
    description = "Create a simple RSI strategy that buys when RSI is below 30 and sells when RSI is above 70"
    
    try:
        strategy_info = generator.generate_strategy(description)
        print(f"Strategy generated successfully: {strategy_info['name']}")
        print(f"Code preview (first 500 chars):")
        print("-" * 50)
        print(strategy_info['code'][:500])
        print("...")
        print("-" * 50)
        print(f"Full code length: {len(strategy_info['code'])} characters")
        
        print("\nChecking for required elements:")
        code = strategy_info['code']
        
        has_class = 'class ' in code
        has_check_signal = 'def check_signal' in code
        has_buy_logic = 'BUY' in code or 'buy' in code
        has_sell_logic = 'SELL' in code or 'sell' in code
        
        print(f"Has class definition: {has_class}")
        print(f"Has check_signal method: {has_check_signal}")
        print(f"Has BUY logic: {has_buy_logic}")
        print(f"Has SELL logic: {has_sell_logic}")
        
        if not has_class or not has_check_signal:
            print("\n!!! PROBLEM: Generated code lacks required structure !!!")
            print("Full generated code:")
            print("=" * 50)
            print(code)
            print("=" * 50)
        
    except Exception as e:
        print(f"Error generating strategy: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ai_generation()
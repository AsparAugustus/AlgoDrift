"""
Test current strategy creation timing
"""
import time
from app.ai.strategy_generator import StrategyGenerator

def test_current_creation():
    print("Testing current strategy creation without progress indicators...")
    start_time = time.time()
    
    generator = StrategyGenerator()
    description = "Create an RSI strategy that buys when RSI is below 30 and sells when above 70"
    
    print("Starting strategy generation...")
    try:
        strategy_info = generator.generate_strategy(description)
        end_time = time.time()
        print(f"✅ Generation completed in {end_time - start_time:.2f}s")
        print(f"Generated strategy: {strategy_info['name']}")
    except Exception as e:
        end_time = time.time() 
        print(f"❌ Error in {end_time - start_time:.2f}s: {e}")

if __name__ == "__main__":
    test_current_creation()
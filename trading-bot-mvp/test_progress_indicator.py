"""
Test the new progress indicator
"""
import time
from app.ai.strategy_generator import StrategyGenerator

def test_progress_indicator():
    print("Testing strategy generation with progress indicator...")
    start_time = time.time()
    
    generator = StrategyGenerator()
    description = "Create an RSI strategy that buys when RSI is below 30 and sells when above 70"
    
    print("Starting strategy generation with progress tracking...")
    try:
        strategy_info = generator.generate_strategy(description, show_progress=True)
        end_time = time.time()
        print(f"\n✅ Generation completed in {end_time - start_time:.2f}s")
        print(f"Generated strategy: {strategy_info['name']}")
        print(f"Has check_signal: {'def check_signal' in strategy_info['code']}")
        print(f"Has get_position_size: {'def get_position_size' in strategy_info['code']}")
        print(f"Has calculate_stops_and_targets: {'def calculate_stops_and_targets' in strategy_info['code']}")
    except Exception as e:
        end_time = time.time() 
        print(f"\n❌ Error in {end_time - start_time:.2f}s: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_progress_indicator()
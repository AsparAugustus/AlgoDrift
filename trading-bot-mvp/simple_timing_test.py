"""
Simple timing test for strategy creation
"""
import time
from app.ai.strategy_generator import StrategyGenerator

def simple_test():
    print("Testing direct strategy generation timing...")
    start = time.time()
    
    generator = StrategyGenerator()
    desc = "RSI strategy, buy below 30 sell above 70"
    
    print("Starting generation...")
    result = generator.generate_strategy(desc, show_progress=False)
    end = time.time()
    
    print(f"Completed in {end-start:.2f}s")
    print(f"Result keys: {result.keys() if result else 'None'}")

if __name__ == "__main__":
    simple_test()
"""
Simple test to see if the AI generates all required methods
"""
from app.ai.gemini_client import GeminiClient

def test_method_generation():
    print("Testing if AI generates all required methods...")
    
    client = GeminiClient()
    
    # Very simple request focused on method generation
    simple_description = "Create a simple strategy with RSI that buys when RSI < 30 and sells when RSI > 70"
    
    try:
        print("Calling AI to generate code...")
        code = client.generate_strategy_code(simple_description)
        
        print("Generated code:")
        print("=" * 50)
        print(code[:1000])  # First 1000 chars
        if len(code) > 1000:
            print("...")
        print("=" * 50)
        
        # Check for required methods
        methods = ['check_signal', 'get_position_size', 'calculate_stops_and_targets']
        print("\nMethod check:")
        for method in methods:
            has_method = f'def {method}' in code
            print(f"Has {method}: {has_method}")
        
        if all(f'def {method}' in code for method in methods):
            print("\n✅ SUCCESS: All required methods generated!")
        else:
            print("\n❌ FAILURE: Some methods are missing")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_method_generation()
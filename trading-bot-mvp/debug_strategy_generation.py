"""
Debug script to understand what's happening with strategy generation
"""
from app.ai.strategy_generator import StrategyGenerator
from app.strategies.validation import validate_strategy_code

def debug_strategy_generation():
    print("Debugging strategy generation issue...")
    
    generator = StrategyGenerator()
    
    # Try to generate a simple RSI strategy
    description = "Create an RSI strategy that buys when RSI is below 30 and sells when above 70"
    
    try:
        print(f"Generating strategy for: {description}")
        strategy_info = generator.generate_strategy(description)
        
        print("Generated strategy info:")
        print(f"Name: {strategy_info['name']}")
        print(f"Code length: {len(strategy_info['code'])}")
        print("\nGenerated code preview:")
        print("-" * 50)
        print(strategy_info['code'][:1000])  # First 1000 chars
        if len(strategy_info['code']) > 1000:
            print("...")
        print("-" * 50)
        
        # Validate the generated code
        print("\nValidating generated code...")
        validation_result = validate_strategy_code(strategy_info['code'])
        
        print(f"Validation result: {validation_result}")
        
        if not validation_result['overall_valid']:
            print("\nValidation failed!")
            print(f"Syntax valid: {validation_result['syntax_valid']}")
            print(f"Execution valid: {validation_result['execution_valid']}")
            print(f"Syntax error: {validation_result['syntax_error']}")
            print(f"Execution error: {validation_result['execution_error']}")
        
        # Try to manually execute the code to see what's in the namespace
        print("\nManually executing code to inspect namespace...")
        namespace = {}
        try:
            exec(strategy_info['code'], namespace)
            print(f"Namespace items: {list(namespace.keys())}")
            
            # Check the StrategyGen class specifically
            if 'StrategyGen' in namespace:
                StrategyGen = namespace['StrategyGen']
                print(f"StrategyGen type: {type(StrategyGen)}")
                print(f"StrategyGen attributes: {[attr for attr in dir(StrategyGen) if not attr.startswith('_')]}")
                
                # Check if it has check_signal
                has_check_signal = hasattr(StrategyGen, 'check_signal')
                print(f"Has check_signal attribute: {has_check_signal}")
                
                if has_check_signal:
                    print(f"check_signal type: {type(getattr(StrategyGen, 'check_signal'))}")
                
                # Try instantiating the class and checking the method
                try:
                    instance = StrategyGen()
                    has_instance_method = hasattr(instance, 'check_signal')
                    print(f"Instance has check_signal method: {has_instance_method}")
                    
                    if has_instance_method:
                        instance_method = getattr(instance, 'check_signal')
                        print(f"Instance check_signal type: {type(instance_method)}")
                        
                except Exception as e:
                    print(f"Error instantiating StrategyGen: {e}")
                    import traceback
                    traceback.print_exc()
                    
        except Exception as e:
            print(f"Error executing generated code: {e}")
            import traceback
            traceback.print_exc()
            
    except Exception as e:
        print(f"Error in strategy generation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_strategy_generation()
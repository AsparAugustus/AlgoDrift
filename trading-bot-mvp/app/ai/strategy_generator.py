import logging
from typing import Dict, Any, Optional
import re
from app.ai.gemini_client import GeminiClient
from app.strategies.data_source_enforcer import enforce_hyperliquid_source
from app.ai.progress_tracker import ProgressTracker, default_progress_callback

logger = logging.getLogger(__name__)

class StrategyGenerator:
    """Generate trading strategies from natural language descriptions"""

    def __init__(self):
        self.gemini_client = GeminiClient()

    def generate_strategy(self, description: str, show_progress: bool = True) -> Dict[str, Any]:
        """
        Generate a trading strategy from a natural language description

        Args:
            description: Natural language description of the strategy
            show_progress: Whether to show progress indicators

        Returns:
            Dictionary containing code, name, description, and parameters
        """
        logger.info(f"Generating strategy from description: {description}")
        
        # Set up progress tracking if requested
        tracker = None
        if show_progress:
            from app.ai.progress_tracker import ProgressTracker, default_progress_callback
            tracker = ProgressTracker(default_progress_callback)
            tracker.update("Starting", 0.0, "Initializing strategy generation")

        try:
            # Generate the strategy code
            if tracker:
                tracker.update("AI Generation", 20.0, "Sending request to AI")
                
            code = self.gemini_client.generate_strategy_code(description)

            # Fix structural issues in the generated code first
            if tracker:
                tracker.update("Code Fixing", 40.0, "Fixing structural issues")
                
            from app.strategies.code_fixer import fix_strategy_code
            code = fix_strategy_code(code)

            # At this point, the code should have correct return values based on the updated prompt
            # but as an additional safeguard, ensure any incorrect return values are fixed
            if tracker:
                tracker.update("Validation Fixes", 60.0, "Applying validation fixes")
                
            from app.strategies.manual_validator import StrategyValidatorService
            validator = StrategyValidatorService()
            fixed_code = validator.fix_common_issues(code)

            # Enforce Hyperliquid as data source
            if tracker:
                tracker.update("Data Source Setup", 70.0, "Setting up Hyperliquid source")
                
            try:
                fixed_code = enforce_hyperliquid_source(fixed_code)
                logger.info("Applied Hyperliquid data source enforcement to generated strategy")
            except Exception as e:
                logger.error(f"Error enforcing Hyperliquid source: {e}")

            # Validate the fixed code
            if tracker:
                tracker.update("Final Validation", 85.0, "Running final validation")
                
            if not self.gemini_client.validate_strategy_code(fixed_code):
                raise ValueError("Generated strategy code is invalid")

            # Use the fixed code
            code = fixed_code

            # Extract strategy name from code
            if tracker:
                tracker.update("Processing", 90.0, "Extracting strategy details")
                
            strategy_name = self._extract_strategy_name(code)

            # Analyze the strategy description to get parameters
            analysis = self.gemini_client.get_strategy_analysis(description)

            # Generate parameters based on analysis
            params = self._generate_parameters(analysis)

            # Add default timeframe if not present in params
            if 'timeframe' not in params:
                params['timeframe'] = '15m'  # Default to 15-minute timeframe

            if tracker:
                tracker.update("Finalizing", 95.0, "Finalizing strategy")
                
            result = {
                'name': strategy_name,
                'description': description,
                'code': code,
                'params': params,
                'analysis': analysis
            }

            logger.info(f"Successfully generated strategy: {strategy_name}")
            
            if tracker:
                tracker.complete()
                
            return result
            
        except Exception as e:
            if tracker:
                tracker.update("Error", 0.0, f"Error: {str(e)[:50]}...")
            raise

    def generate_strategy_with_progress(self, description: str, task_id: str) -> Dict[str, Any]:
        """
        Generate a trading strategy with progress tracking

        Args:
            description: Natural language description of the strategy
            task_id: Unique identifier for the progress tracking

        Returns:
            Dictionary containing code, name, description, and parameters
        """
        logger.info(f"Generating strategy from description (with progress): {description}")
        
        from app.utils.progress_tracker import ProgressTracker, create_progress_callback
        
        # Create a progress tracker for this task
        tracker = ProgressTracker(task_id)
        
        try:
            # Generate the strategy code
            tracker.update("AI Generation", 20.0, "Sending request to AI")
                
            code = self.gemini_client.generate_strategy_code(description)

            # Fix structural issues in the generated code first
            tracker.update("Code Fixing", 40.0, "Fixing structural issues")
                
            from app.strategies.code_fixer import fix_strategy_code
            code = fix_strategy_code(code)

            # At this point, the code should have correct return values based on the updated prompt
            # but as an additional safeguard, ensure any incorrect return values are fixed
            tracker.update("Validation Fixes", 60.0, "Applying validation fixes")
                
            from app.strategies.manual_validator import StrategyValidatorService
            validator = StrategyValidatorService()
            fixed_code = validator.fix_common_issues(code)

            # Enforce Hyperliquid as data source
            tracker.update("Data Source Setup", 70.0, "Setting up Hyperliquid source")
                
            try:
                fixed_code = enforce_hyperliquid_source(fixed_code)
                logger.info("Applied Hyperliquid data source enforcement to generated strategy")
            except Exception as e:
                logger.error(f"Error enforcing Hyperliquid source: {e}")

            # Validate the fixed code
            tracker.update("Final Validation", 85.0, "Running final validation")
                
            if not self.gemini_client.validate_strategy_code(fixed_code):
                tracker.fail("Generated strategy code is invalid")
                raise ValueError("Generated strategy code is invalid")

            # Use the fixed code
            code = fixed_code

            # Extract strategy name from code
            tracker.update("Processing", 90.0, "Extracting strategy details")
                
            strategy_name = self._extract_strategy_name(code)

            # Analyze the strategy description to get parameters
            analysis = self.gemini_client.get_strategy_analysis(description)

            # Generate parameters based on analysis
            params = self._generate_parameters(analysis)

            # Add default timeframe if not present in params
            if 'timeframe' not in params:
                params['timeframe'] = '15m'  # Default to 15-minute timeframe

            tracker.update("Finalizing", 95.0, "Finalizing strategy")
                
            result = {
                'name': strategy_name,
                'description': description,
                'code': code,
                'params': params,
                'analysis': analysis
            }

            logger.info(f"Successfully generated strategy: {strategy_name}")
            
            tracker.complete(result)
            
            return result
            
        except Exception as e:
            tracker.update("Error", 0.0, f"Error: {str(e)[:50]}...")
            tracker.fail(str(e))
            raise

    def _extract_strategy_name(self, code: str) -> str:
        """
        Extract strategy class name from generated code

        Args:
            code: Generated strategy code

        Returns:
            Strategy class name
        """
        # Look for class definition like: class StrategyName(BaseStrategy):
        class_match = re.search(r'class\s+(\w+)\s*\(', code)
        if class_match:
            return class_match.group(1)

        # Default name if not found
        return "GeneratedStrategy"

    def _generate_parameters(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate default parameters based on strategy analysis

        Args:
            analysis: Analysis of the strategy description

        Returns:
            Dictionary of default parameters
        """
        params = {
            'risk_per_trade': 0.01,  # 1% per trade
            'max_position_size': 0.1   # Max 10% of balance
        }

        # Add indicator-specific parameters based on analysis
        indicators = analysis.get('indicators', [])
        for indicator in indicators:
            if indicator.lower() == 'rsi':
                params['rsi_period'] = 14
                params['rsi_oversold'] = 30
                params['rsi_overbought'] = 70
            elif indicator.lower() in ['macd', 'moving average', 'sma', 'ema']:
                params['ma_period'] = 20
            elif indicator.lower() == 'atr':
                params['atr_period'] = 14
                params['stop_multiplier'] = 1.5
            elif indicator.lower() == 'bollinger':
                params['bb_period'] = 20
                params['bb_std'] = 2

        return params

    def refine_strategy(self, description: str, feedback: str) -> Dict[str, Any]:
        """
        Refine an existing strategy based on feedback

        Args:
            description: Original strategy description
            feedback: User feedback on the generated strategy

        Returns:
            Refined strategy dictionary
        """
        logger.info(f"Refining strategy with feedback: {feedback}")

        # Combine original description with feedback
        refined_description = f"Original strategy: {description}\n\nRefinement needed: {feedback}"

        # Generate refined strategy
        return self.generate_strategy(refined_description)

    def convert_to_executable_class(self, code: str) -> Any:
        """
        Convert the strategy code string into an executable class object

        Args:
            code: Strategy code as a string

        Returns:
            Executable class object
        """
        try:
            # Execute the code in a local namespace
            local_namespace = {}
            exec(code, local_namespace)

            # Find the class defined in the code
            for name, obj in local_namespace.items():
                if isinstance(obj, type) and name != 'BaseStrategy':
                    logger.info(f"Found strategy class: {name}")
                    return obj

            # If no class found, return None
            logger.warning("No strategy class found in the generated code")
            return None

        except Exception as e:
            logger.error(f"Error converting code to executable class: {e}")
            raise
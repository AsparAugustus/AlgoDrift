import google.generativeai as genai
import logging
from typing import Dict, Any
from app.config import Config

logger = logging.getLogger(__name__)

class GeminiClient:
    """Client for interacting with Google's Gemini AI API"""

    def __init__(self):
        api_key = Config.GEMINI_API_KEY
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",  # Changed to flash model for cost efficiency and speed
            generation_config={
                "temperature": 0.1,  # Lower temperature for more consistent, predictable code
                "max_output_tokens": 8192,  # Increase token limit for full strategy generation
                "candidate_count": 1,
            },
            # No safety filters needed for code generation
        )

    def generate_strategy_code(self, description: str) -> str:
        """
        Generate trading strategy code from natural language description

        Args:
            description: Natural language description of the trading strategy

        Returns:
            Generated Python strategy code
        """
        # Better prompt that's more specific about the expected format
        prompt = f"""
You are an expert cryptocurrency trading bot developer. Create a concise Python class for a trading strategy based on this description: {description}

IMPORTANT: Generate ONLY Python code with these exact requirements (PRIORITY ORDER - generate in this order):
1. MUST include ALL three required methods: check_signal, get_position_size, calculate_stops_and_targets
2. Generate minimal, functional code that fits within token limits

REQUIRED STRUCTURE:
1. START with these imports:
import pandas as pd
import numpy as np
from typing import Dict, Optional

2. Create class StrategyGen with __init__ method

3. CRITICAL: Generate check_signal method FIRST with signature: 
   def check_signal(self, df: pd.DataFrame) -> str or None
   - Return ONLY: 'BUY', 'SELL', or None
   - Include both entry and exit conditions
   - For RSI strategies: BUY when RSI < 30, SELL when RSI > 70

4. Generate get_position_size method with signature:
   def get_position_size(self, balance: float, atr: float, entry_price: float = None) -> float

5. Generate calculate_stops_and_targets method with signature:
   def calculate_stops_and_targets(self, entry_price: float, atr: float, is_long: bool = True) -> tuple

Generate ONLY the Python code with no explanations. Essential: Method #3 (check_signal) MUST be included or the strategy will fail:
"""

        try:
            logger.info(f"Generating strategy code for description: {description}")
            response = self.model.generate_content(prompt)

            # Check for safety issues or blocking first
            if hasattr(response, 'prompt_feedback') and response.prompt_feedback:
                if hasattr(response.prompt_feedback, 'block_reason') and response.prompt_feedback.block_reason:
                    logger.error(f"Prompt blocked by safety filter: {response.prompt_feedback.block_reason}")
                    raise ValueError(f"Prompt blocked by safety filter: {response.prompt_feedback.block_reason}")

            # Check candidates
            if not response.candidates or len(response.candidates) == 0:
                logger.error("No candidates returned from Gemini")
                raise ValueError("No response candidates returned from Gemini API")

            # Get the first candidate
            candidate = response.candidates[0]
            
            # Check the finish reason
            finish_reason_map = {
                1: "STOP - Natural stop",
                2: "MAX_TOKENS - Max token limit reached",
                3: "SAFETY - Stopped by safety filters",
                4: "RECITATION - Stopped by recitation filters",
                5: "OTHER - Other reason"
            }
            finish_reason = candidate.finish_reason
            logger.debug(f"Gemini finish reason: {finish_reason} ({finish_reason_map.get(finish_reason, 'Unknown')})")
            
            # If the finish reason indicates a safety issue
            if finish_reason == 3:  # SAFETY
                logger.error("Response blocked by safety filters")
                raise ValueError("Generated response blocked by safety filters")
            elif finish_reason == 2:  # MAX_TOKENS
                logger.warning("Response truncated due to max token limit - the strategy might be incomplete")
            
            # Check safety ratings for the candidate
            if hasattr(candidate, 'safety_ratings'):
                safety_ratings = candidate.safety_ratings
                if safety_ratings:
                    for rating in safety_ratings:
                        if hasattr(rating, 'category') and hasattr(rating, 'probability') and rating.probability and rating.probability in ['HIGH', 'MEDIUM']:
                            logger.warning(f"Safety rating triggered: {rating.category} with {rating.probability} probability")

            # Try to extract the content
            code = None
            
            # Approach 1: Try using the .text property directly
            try:
                code = response.text
                # Handle case where response.text is a mock object during testing
                if hasattr(code, '__len__'):
                    logger.debug(f"Successfully retrieved text from response: {len(code) if code else 0} characters")
                else:
                    # If code doesn't have a __len__ method (like a mock), try to get from parts
                    code = None
            except (IndexError, AttributeError) as e:
                logger.error(f"Error accessing response.text: {e}")
                code = None  # Set to None to fall back to candidate content extraction
            except TypeError as e:
                logger.error(f"Type error accessing response.text: {e}")
                code = None  # Set to None to fall back to candidate content extraction

            # If the text property didn't work or was empty, try candidate content
            if not code:
                # If direct access to .text fails, try to get from candidate content
                if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                    parts = candidate.content.parts
                    if parts and hasattr(parts[0], 'text'):
                        code = parts[0].text

            # If still no code, check the content parts directly
            if not code or len(code.strip()) == 0:
                if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                    parts = candidate.content.parts
                    if parts:
                        # Handle different types of parts
                        for part in parts:
                            if hasattr(part, 'text'):
                                code = part.text
                                break
                            elif hasattr(part, 'function_call'):
                                logger.warning("Response contains function call - this shouldn't happen for code generation")
                                # Skip for this case since it's not code

            # If still no code, raise an error with more information
            if not code or len(code.strip()) == 0:
                error_msg = "No code returned from Gemini API - possible causes: safety filters, content policy restrictions, or empty response."
                if finish_reason == 2:
                    error_msg += " The response was likely truncated due to token limits."
                elif finish_reason == 3:
                    error_msg += " The response was blocked by safety filters."
                logger.error(error_msg)
                raise ValueError(error_msg)

            code = code.strip()

            # Remove markdown code block markers if present
            if code.startswith('```python'):
                code = code[11:]  # Remove '```python'
            elif code.startswith('```'):
                code = code[3:]   # Remove '```'

            if code.endswith('```'):
                code = code[:-3]  # Remove ending '```'

            code = code.strip()
            
            # Check if code starts with a partial word (e.g., 'mport' instead of 'import')
            # This can happen when the API returns a truncated response
            if code and not code.startswith('import') and 'import' in code[:50]:  # Look for import in first 50 chars
                # Try to find where 'import' appears and rebuild from there
                import_idx = code.find('import')
                if import_idx > 0:  # If import is found but not at the start
                    logger.warning(f"Code starts with partial word. Reconstructing from 'import' at position {import_idx}")
                    code = code[import_idx:]
            
            # Additional validation - if first few lines don't look like Python imports/defs, try to reconstruct
            first_lines = code.split('\n')[:5]  # Look at first 5 lines
            has_valid_start = any(line.strip().startswith(('import', 'from', 'class', 'def', '#')) for line in first_lines if line.strip())
            
            if not has_valid_start and len(code) > 50:
                logger.warning("Generated code doesn't start with valid Python. Looking for valid start...")
                # Look for the first valid Python statement in the content
                for i, char in enumerate(code):
                    if char == 'i' and code[i:i+6] == 'import':
                        # Found an import statement, rebuild from here
                        code = code[i:]
                        logger.info(f"Reconstructed code starting from import statement at position {i}")
                        break
            
            # Ensure proper imports are included - manually add pandas import if missing
            # Check if pandas import exists
            if 'import pandas' not in code and 'from pandas' not in code:
                # Add pandas import at the beginning
                code = "import pandas as pd\n" + code
                logger.info("Added missing 'import pandas as pd' to generated strategy code")
            
            # Also make sure numpy import exists
            if 'import numpy' not in code and 'from numpy' not in code:
                # Add numpy import if not already present
                if "import pandas as pd\n" == code[:17]:  # If we just added pandas line
                    code = "import pandas as pd\nimport numpy as np\n" + code[17:]
                else:
                    code = "import pandas as pd\nimport numpy as np\n" + code

            logger.debug(f"Generated strategy code: {len(code)} characters")
            return code

        except ValueError:
            # Re-raise ValueError as is since it's our custom error message
            raise
        except IndexError as e:
            logger.error(f"Index error when accessing response: {e}")
            raise ValueError("Could not access response content - likely due to safety filters blocking code generation")
        except Exception as e:
            logger.error(f"Unexpected error generating strategy code: {e}")
            raise ValueError(f"Unexpected error during strategy generation: {str(e)}")

    def validate_strategy_code(self, code: str) -> bool:
        """
        Validate that the generated code is syntactically correct

        Args:
            code: Python code to validate

        Returns:
            True if valid, False otherwise
        """
        try:
            # Try to compile the code to check for syntax errors
            compile(code, '<string>', 'exec')
            logger.info("Strategy code validated successfully")
            return True
        except SyntaxError as e:
            logger.error(f"Syntax error in generated strategy: {e}")
            return False
        except Exception as e:
            logger.error(f"Error validating strategy: {e}")
            return False

    def get_strategy_analysis(self, description: str) -> Dict[str, Any]:
        """
        Analyze a strategy description to identify key components

        Args:
            description: Natural language description of the trading strategy

        Returns:
            Dictionary with analysis of strategy components
        """
        prompt = f"""
        Analyze this trading strategy description and identify:
        1. The trading indicators mentioned or implied
        2. The entry conditions
        3. The exit conditions
        4. The risk management elements
        5. The timeframes suggested
        6. Any specific cryptocurrencies or markets

        Description: "{description}"

        Respond in JSON format with keys: indicators, entry_conditions, exit_conditions,
        risk_management, timeframes, markets
        """

        try:
            response = self.model.generate_content(prompt)
            # The response needs to be parsed as JSON
            # For now, return a basic structure
            return {
                'indicators': ['RSI', 'Moving Average'],  # Placeholder
                'entry_conditions': ['Price crosses above moving average'],  # Placeholder
                'exit_conditions': ['Stop loss at 2% below entry'],  # Placeholder
                'risk_management': ['Position sizing based on ATR'],  # Placeholder
                'timeframes': ['15 minutes'],  # Placeholder
                'markets': ['Cryptocurrency']  # Placeholder
            }
        except Exception as e:
            logger.error(f"Error analyzing strategy description: {e}")
            return {}
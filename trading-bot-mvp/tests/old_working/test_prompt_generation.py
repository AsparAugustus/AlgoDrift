"""
TDD Tests for AI Strategy Generation Pipeline - Prompt Generation
"""
import pytest
from unittest.mock import Mock, patch
import sys
import os

# Add the parent directory to sys.path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ai.strategy_generator import StrategyGenerator


class TestPromptGeneration:
    """TDD Tests for the prompt generation"""

    @patch('app.ai.gemini_client.genai.GenerativeModel')
    def test_system_prompt_includes_all_parameters_and_example(self, mock_generative_model):
        """
        TDD Test 13: Verify that the system prompt fed to the AI includes all required parameters
        and an example strategy structure.
        """
        # ARRANGE: Mock the generate_content method of the GenerativeModel
        mock_instance = mock_generative_model.return_value
        mock_response = Mock()
        mock_candidate = Mock()
        mock_candidate.finish_reason = 1  # STOP
        mock_candidate.safety_ratings = []
        mock_response.candidates = [mock_candidate]
        mock_response.text = '''import pandas as pd
import numpy as np
from typing import Dict, Optional

class StrategyGen:
    def __init__(self):
        self.params = {"rsi_period": 14}
    
    def check_signal(self, df: pd.DataFrame) -> str:
        return 'BUY'
    
    def get_position_size(self, balance: float, atr: float, entry_price: float = None) -> float:
        return 0.01
    
    def calculate_stops_and_targets(self, entry_price: float, atr: float, is_long: bool = True) -> tuple:
        return 0.0, 0.0'''
        mock_instance.generate_content.return_value = mock_response

        strategy_description = "A simple test strategy"
        generator = StrategyGenerator()

        # ACT: Call the generate_strategy method
        generator.generate_strategy(strategy_description)

        # ASSERT: Check that generate_content was called
        mock_instance.generate_content.assert_called_once()

        # ASSERT: Extract the prompt that was sent to the AI
        actual_prompt = mock_instance.generate_content.call_args[0][0]

        # ASSERT: Verify key elements of the prompt
        assert "You are an expert cryptocurrency trading bot developer." in actual_prompt
        assert "IMPORTANT: Generate ONLY Python code with these exact requirements" in actual_prompt
        assert "MUST include ALL three required methods: check_signal, get_position_size, calculate_stops_and_targets" in actual_prompt
        assert "REQUIRED STRUCTURE:" in actual_prompt
        assert "import pandas as pd" in actual_prompt
        assert "import numpy as np" in actual_prompt
        assert "from typing import Dict, Optional" in actual_prompt
        assert "Create class StrategyGen with __init__ method" in actual_prompt
        assert "CRITICAL: Generate check_signal method FIRST with signature:" in actual_prompt
        assert "def check_signal(self, df: pd.DataFrame) -> str or None" in actual_prompt
        assert "- Return ONLY: 'BUY', 'SELL', or None" in actual_prompt
        assert "- For RSI strategies: BUY when RSI < 30, SELL when RSI > 70" in actual_prompt
        assert "def get_position_size(self, balance: float, atr: float, entry_price: float = None) -> float" in actual_prompt
        assert "def calculate_stops_and_targets(self, entry_price: float, atr: float, is_long: bool = True) -> tuple" in actual_prompt
        assert "Generate ONLY the Python code with no explanations." in actual_prompt
        assert f"description: {strategy_description}" in actual_prompt.lower()

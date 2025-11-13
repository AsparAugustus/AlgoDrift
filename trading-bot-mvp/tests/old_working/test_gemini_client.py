import pytest
import os
from unittest.mock import Mock, patch
from app.ai.gemini_client import GeminiClient
from app.config import Config
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class TestGeminiClient:
    """Tests for GeminiClient with TDD approach"""
    
    def test_initialization_with_valid_api_key(self):
        """Test GeminiClient initializes with valid API key"""
        # This test would run if we had the required environment
        if Config.GEMINI_API_KEY:
            client = GeminiClient()
            assert client is not None
        else:
            # Skip if no API key is available
            pass
    
    @patch('app.ai.gemini_client.genai')
    def test_generate_strategy_code_with_valid_description(self, mock_genai):
        """Test generate_strategy_code returns valid code for valid description"""
        # Setup mock
        mock_model = Mock()
        mock_genai.configure = Mock()
        mock_genai.GenerativeModel.return_value = mock_model
        
        # Mock response with valid code
        mock_response = Mock()
        mock_candidate = Mock()
        mock_content = Mock()
        mock_part = Mock()
        
        # Valid Python code (starting with import to avoid truncation issues)
        mock_part.text = """
import pandas as pd
import numpy as np

class StrategyGen:
    def __init__(self):
        self.position = None
    
    def check_signal(self, df):
        return 'BUY'
    
    def get_position_size(self):
        return 0.1
"""
        mock_content.parts = [mock_part]
        mock_candidate.content = mock_content
        mock_candidate.finish_reason = 1  # STOP
        mock_candidate.safety_ratings = []
        
        mock_response.candidates = [mock_candidate]
        mock_response.prompt_feedback = Mock()
        mock_response.prompt_feedback.block_reason = 0
        mock_response.prompt_feedback.safety_ratings = []
        
        mock_model.generate_content.return_value = mock_response
        
        # Create client and test
        client = GeminiClient()
        description = "Buy when price drops 10%, sell when it recovers 5%"
        
        result = client.generate_strategy_code(description)
        
        assert result is not None
        assert "class StrategyGen" in result
        assert "check_signal" in result
        assert "get_position_size" in result
        assert client.validate_strategy_code(result) == True
    
    @patch('app.ai.gemini_client.genai')
    def test_generate_strategy_code_with_truncated_response(self, mock_genai):
        """Test generate_strategy_code handles truncated response with partial words"""
        # Setup mock
        mock_model = Mock()
        mock_genai.configure = Mock()
        mock_genai.GenerativeModel.return_value = mock_model
        
        # Mock response with truncated code (starting with 'mport' instead of 'import')
        mock_response = Mock()
        mock_candidate = Mock()
        mock_content = Mock()
        mock_part = Mock()
        
        # Code that starts with a truncated word
        mock_part.text = """
mport pandas as pd
import numpy as np

class StrategyGen:
    def __init__(self):
        self.position = None
    
    def check_signal(self, df):
        return 'BUY'
"""
        mock_content.parts = [mock_part]
        mock_candidate.content = mock_content
        mock_candidate.finish_reason = 1  # STOP
        mock_candidate.safety_ratings = []
        
        mock_response.candidates = [mock_candidate]
        mock_response.prompt_feedback = Mock()
        mock_response.prompt_feedback.block_reason = 0
        mock_response.prompt_feedback.safety_ratings = []
        
        mock_model.generate_content.return_value = mock_response
        
        # Create client and test
        client = GeminiClient()
        description = "Buy when price drops 10%"
        
        result = client.generate_strategy_code(description)
        
        # The result should be reconstructed to start with 'import'
        assert result is not None
        assert result.strip().startswith('import ')
        assert "class StrategyGen" in result
        assert client.validate_strategy_code(result) == True
    
    @patch('app.ai.gemini_client.genai')
    def test_generate_strategy_code_with_empty_response(self, mock_genai):
        """Test generate_strategy_code handles empty response"""
        # Setup mock
        mock_model = Mock()
        mock_genai.configure = Mock()
        mock_genai.GenerativeModel.return_value = mock_model
        
        # Mock response with no candidates
        mock_response = Mock()
        mock_response.candidates = []
        mock_response.prompt_feedback = Mock()
        mock_response.prompt_feedback.block_reason = 0
        mock_response.prompt_feedback.safety_ratings = []
        
        mock_model.generate_content.return_value = mock_response
        
        # Create client and test
        client = GeminiClient()
        description = "Buy when price drops 10%"
        
        # Should raise a ValueError
        with pytest.raises(ValueError) as exc_info:
            client.generate_strategy_code(description)
        
        assert "No response candidates returned from Gemini API" in str(exc_info.value)
    
    def test_validate_strategy_code_with_valid_code(self):
        """Test validate_strategy_code returns True for valid Python code"""
        client = GeminiClient()
        valid_code = """
import pandas as pd

class StrategyGen:
    def __init__(self):
        self.position = None
    
    def check_signal(self, df):
        return 'BUY'
    
    def get_position_size(self):
        return 0.1
"""
        result = client.validate_strategy_code(valid_code)
        assert result == True
    
    def test_validate_strategy_code_with_invalid_code(self):
        """Test validate_strategy_code returns False for invalid Python code"""
        client = GeminiClient()
        invalid_code = """
import pandas as pd

class StrategyGen:
    def __init__(self):
        self.position = None
    
    def check_signal(self, df:
        return 'BUY'  # Invalid syntax: missing closing parenthesis for parameter
"""
        result = client.validate_strategy_code(invalid_code)
        assert result == False
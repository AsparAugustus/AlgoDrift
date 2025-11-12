import pytest
import tempfile
import os
from unittest.mock import Mock, patch
from app.ai.strategy_generator import StrategyGenerator

class TestStrategyGenerator:
    """Tests for natural language to strategy conversion"""

    @pytest.fixture
    def generator(self):
        """Create generator for each test"""
        return StrategyGenerator()

    def test_generate_strategy_returns_proper_dictionary(self, generator):
        """Strategy generation should return name, code, params, and description"""
        description = "Buy when RSI is below 30 and sell when it's above 70"
        
        # Since this calls the real Gemini API, we'll mock the gemini_client
        with patch.object(generator.gemini_client, 'generate_strategy_code') as mock_gen:
            mock_gen.return_value = '''
import pandas as pd
import logging
from app.strategies.base import BaseStrategy

logger = logging.getLogger(__name__)

class GeneratedStrategy(BaseStrategy):
    def __init__(self):
        super().__init__('GeneratedStrategy', {})
    
    def check_signal(self, df):
        return 'BUY'  # Simplified
    
    def get_position_size(self, balance: float, atr: float):
        return 0.1
'''
            with patch.object(generator.gemini_client, 'validate_strategy_code', return_value=True):
                with patch.object(generator.gemini_client, 'get_strategy_analysis', return_value={}):
                    result = generator.generate_strategy(description)
        
        assert 'name' in result
        assert 'description' in result
        assert 'code' in result
        assert 'params' in result
        assert result['description'] == description

    def test_extract_strategy_name_from_code(self, generator):
        """Should extract correct strategy name from code"""
        code = '''
class MyCustomStrategy(BaseStrategy):
    def __init__(self):
        super().__init__('MyCustomStrategy', {})
'''
        
        name = generator._extract_strategy_name(code)
        assert name == 'MyCustomStrategy'

    def test_extract_strategy_name_defaults_correctly(self, generator):
        """Should default to GeneratedStrategy if no class found"""
        code = '# Just a comment'
        
        name = generator._extract_strategy_name(code)
        assert name == 'GeneratedStrategy'

    def test_generate_parameters_based_on_analysis(self, generator):
        """Should generate appropriate parameters based on strategy analysis"""
        analysis = {
            'indicators': ['RSI', 'ATR'],
        }
        
        params = generator._generate_parameters(analysis)
        
        # Should include default parameters
        assert 'risk_per_trade' in params
        assert 'max_position_size' in params
        
        # Should include RSI parameters
        assert 'rsi_period' in params
        assert 'rsi_oversold' in params
        assert 'rsi_overbought' in params
        
        # Should include ATR parameters
        assert 'atr_period' in params
        assert 'stop_multiplier' in params

    def test_generate_parameters_for_moving_average(self, generator):
        """Should generate MA parameters for MA-related strategies"""
        analysis = {
            'indicators': ['Moving Average'],
        }
        
        params = generator._generate_parameters(analysis)
        
        assert 'ma_period' in params
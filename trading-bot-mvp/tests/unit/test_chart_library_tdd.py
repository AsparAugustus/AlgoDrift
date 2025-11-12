import pytest
from bs4 import BeautifulSoup
import os
from app.main import app
from fastapi.testclient import TestClient

class TestChartLibraryTDD:
    """TDD tests for chart library availability in HTML pages"""
    
    def test_backtest_page_includes_plotly_script(self):
        """Test that backtest page includes Plotly.js script tag"""
        # Load the backtest.html template
        with open('templates/backtest.html', 'r') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Check if plotly script is included in head
        plotly_scripts = soup.find_all('script', src=lambda x: x and 'plotly' in x.lower())
        
        print(f"Found {len(plotly_scripts)} Plotly scripts in backtest.html")
        
        if plotly_scripts:
            for script in plotly_scripts:
                print(f"Plotly script: {script.get('src')}")
        
        assert len(plotly_scripts) >= 1, "Backtest page should include Plotly.js script"
    
    def test_strategy_list_page_includes_charting_library(self):
        """Test that strategy list page has charting script included"""
        # Load the strategy list template
        with open('templates/strategy-list.html', 'r') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Check for charting scripts
        charting_scripts = []
        for script in soup.find_all('script', src=True):
            src = script.get('src').lower()
            if 'plotly' in src or 'chart' in src or 'd3' in src:
                charting_scripts.append(src)
        
        print(f"Found {len(charting_scripts)} charting scripts in strategy-list.html")
        for script in charting_scripts:
            print(f"Charting script: {script}")
        
        # At least one charting library should be available
        assert len(charting_scripts) >= 1, "Strategy list page should include charting library"
    
    def test_strategy_creator_page_includes_charting_support(self):
        """Test that strategy creator page has charting script included"""
        # Load the strategy creator template
        with open('templates/strategy-creator.html', 'r') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Check for charting scripts
        charting_scripts = []
        for script in soup.find_all('script', src=True):
            src = script.get('src').lower()
            if 'plotly' in src or 'chart' in src or 'd3' in src:
                charting_scripts.append(src)
        
        print(f"Found {len(charting_scripts)} charting scripts in strategy-creator.html")
        for script in charting_scripts:
            print(f"Charting script: {script}")
        
        # Charting library should be included for visualizing generated strategies
        assert len(charting_scripts) >= 1, "Strategy creator page should include charting library"
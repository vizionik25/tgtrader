"""
Test utilities and fixtures for the test suite.
"""

import pytest
from unittest.mock import Mock
from src.config.config_manager import ConfigManager


@pytest.fixture
def mock_config():
    """Create a mock configuration for testing."""
    config = Mock(spec=ConfigManager)
    
    # Mock configuration values
    config.pocketoption = {
        'username': 'test_user',
        'password': 'test_pass',
        'demo_mode': True,
        'api_url': 'https://test.pocketoption.com/api'
    }
    
    config.mcp = {
        'server_url': 'http://localhost:3000',
        'timeout': 30,
        'retry_attempts': 3
    }
    
    config.risk_management = {
        'max_position_size': 10.0,
        'max_daily_loss': 100.0,
        'max_concurrent_trades': 5,
        'stop_loss_percentage': 0.05
    }
    
    config.telegram = {
        'channels': ['test_channel_1', 'test_channel_2']
    }
    
    config.logging_config = {
        'level': 'DEBUG',
        'file': 'logs/test.log'
    }
    
    config.trading = {
        'default_amount': 1.0,
        'currency': 'USD',
        'auto_trade': False
    }
    
    return config


@pytest.fixture
def sample_signal_data():
    """Create sample signal data for testing."""
    return {
        'id': 'test_signal_123',
        'text': 'CALL EURUSD 5M $10 🎯80%',
        'timestamp': 1609459200,  # 2021-01-01 00:00:00 UTC
        'channel': 'test_channel',
        'user': 'signal_provider'
    }
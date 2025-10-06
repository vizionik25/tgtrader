"""
Test suite for the signal processor module.
"""

import pytest
from datetime import datetime
from src.signal_processor.signal_processor import SignalProcessor, TradingSignal, SignalType, SignalStatus
from src.config.config_manager import ConfigManager


class TestSignalProcessor:
    """Test cases for SignalProcessor class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        # Create a mock config
        self.config = ConfigManager()
        self.processor = SignalProcessor(self.config)
        
    def test_parse_basic_signal(self):
        """Test parsing a basic trading signal."""
        message_data = {
            'id': 'test_123',
            'text': 'CALL EURUSD 5M $10',
            'timestamp': datetime.now().timestamp()
        }
        
        signal = self.processor.process_signal(message_data)
        
        assert signal is not None
        assert signal.signal_type == SignalType.CALL
        assert signal.asset == 'EURUSD'
        assert signal.expiry_time == 5
        assert signal.amount == 10.0
        
    def test_parse_signal_with_confidence(self):
        """Test parsing signal with confidence percentage."""
        message_data = {
            'id': 'test_124',
            'text': 'PUT GBPUSD 3 minutes - $15 🎯85%',
            'timestamp': datetime.now().timestamp()
        }
        
        signal = self.processor.process_signal(message_data)
        
        assert signal is not None
        assert signal.signal_type == SignalType.PUT
        assert signal.asset == 'GBPUSD'
        assert signal.confidence == 0.85
        
    def test_invalid_signal_format(self):
        """Test handling of invalid signal format."""
        message_data = {
            'id': 'test_125',
            'text': 'This is not a trading signal',
            'timestamp': datetime.now().timestamp()
        }
        
        signal = self.processor.process_signal(message_data)
        
        assert signal is None
        
    def test_signal_validation(self):
        """Test signal validation logic."""
        # Create a valid signal
        signal = TradingSignal(
            signal_id='test_signal',
            signal_type=SignalType.CALL,
            asset='EURUSD',
            expiry_time=5,
            amount=10.0,
            confidence=0.8,
            timestamp=datetime.now(),
            raw_message='test message'
        )
        
        # Should be invalid initially (status is PENDING)
        assert not signal.is_valid()
        
        # Set status to VALID
        signal.status = SignalStatus.VALID
        assert signal.is_valid()
        
        # Test invalid asset - set status back to PENDING and let validation run
        signal.asset = 'INVALID'
        signal.status = SignalStatus.PENDING
        # Run through processor validation
        status = self.processor._validate_signal(signal)
        signal.status = status
        assert not signal.is_valid()


if __name__ == '__main__':
    pytest.main([__file__])
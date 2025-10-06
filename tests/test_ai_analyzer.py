"""
Test suite for the Gemini AI analyzer module.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from src.ai_model.gemini_analyzer import GeminiAIAnalyzer, AIDecision, AIAnalysis
from src.config.config_manager import ConfigManager


class TestGeminiAIAnalyzer:
    """Test cases for GeminiAIAnalyzer class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        # Create a mock config
        self.config = Mock(spec=ConfigManager)
        self.config.get.return_value = {
            'model': 'gemini-2.5-flash',
            'temperature': 0.7,
            'max_tokens': 1000,
            'min_confidence': 0.7
        }
        self.config.risk_management = {
            'ai_risk_tolerance': 0.6
        }
        
        self.analyzer = GeminiAIAnalyzer(self.config)
        
    def test_initialization(self):
        """Test AI analyzer initialization."""
        assert self.analyzer.model_name == 'gemini-2.5-flash'
        assert self.analyzer.temperature == 0.7
        assert self.analyzer.max_tokens == 1000
        assert self.analyzer.min_confidence_threshold == 0.7
        assert self.analyzer.risk_tolerance == 0.6
        assert self.analyzer.model is None  # Not initialized yet
        
    @pytest.mark.asyncio
    async def test_initialization_without_genai(self):
        """Test initialization when google-generativeai is not available."""
        with patch('src.ai_model.gemini_analyzer.genai', None):
            analyzer = GeminiAIAnalyzer(self.config)
            
            with pytest.raises(RuntimeError, match="google-generativeai package not installed"):
                await analyzer.initialize("test-api-key")
                
    def test_create_analysis_prompt(self):
        """Test prompt creation for signal analysis."""
        signal_data = {
            'text': 'CALL EURUSD 5M $10 🎯85%',
            'asset': 'EURUSD',
            'signal_type': 'CALL',
            'timestamp': '2024-01-01 12:00:00'
        }
        
        market_data = {
            'volatility': 'high',
            'trend': 'bullish'
        }
        
        prompt = self.analyzer._create_analysis_prompt(signal_data, market_data)
        
        # Check that prompt contains key elements
        assert 'CALL EURUSD 5M $10' in prompt
        assert 'EURUSD' in prompt
        assert 'CALL' in prompt
        assert 'execute|reject|analyze|insufficient' in prompt
        assert 'confidence' in prompt
        assert 'risk_assessment' in prompt
        assert 'volatility' in prompt  # Market data included
        
    def test_parse_ai_response_valid_json(self):
        """Test parsing valid AI response."""
        response_text = '''
        {
            "decision": "execute",
            "confidence": 0.85,
            "reasoning": "Strong signal with good market conditions",
            "risk_assessment": "Low to moderate risk",
            "suggested_amount": 10.0,
            "suggested_expiry": 5,
            "market_context": "Bullish trend continues"
        }
        '''
        
        analysis = self.analyzer._parse_ai_response(response_text)
        
        assert analysis.decision == AIDecision.EXECUTE_TRADE
        assert analysis.confidence == 0.85
        assert analysis.reasoning == "Strong signal with good market conditions"
        assert analysis.risk_assessment == "Low to moderate risk"
        assert analysis.suggested_amount == 10.0
        assert analysis.suggested_expiry == 5
        assert analysis.market_context == "Bullish trend continues"
        
    def test_parse_ai_response_invalid_json(self):
        """Test parsing invalid AI response."""
        response_text = "This is not valid JSON response"
        
        analysis = self.analyzer._parse_ai_response(response_text)
        
        # Should fall back to text parsing
        assert analysis.decision == AIDecision.INSUFFICIENT_DATA
        assert analysis.confidence == 0.0
        assert "Fallback parsing" in analysis.reasoning
        
    def test_parse_ai_response_fallback_execute(self):
        """Test fallback parsing when JSON fails but contains 'execute'."""
        response_text = "I recommend to execute this trade based on the analysis"
        
        analysis = self.analyzer._parse_ai_response(response_text)
        
        assert analysis.decision == AIDecision.EXECUTE_TRADE
        assert analysis.confidence == 0.5  # Default fallback confidence
        
    def test_parse_ai_response_fallback_reject(self):
        """Test fallback parsing when JSON fails but contains 'reject'."""
        response_text = "I recommend to reject this trade due to high risk"
        
        analysis = self.analyzer._parse_ai_response(response_text)
        
        assert analysis.decision == AIDecision.REJECT_TRADE
        assert analysis.confidence == 0.6
        
    @pytest.mark.asyncio
    async def test_should_execute_trade_valid(self):
        """Test trade execution decision with valid analysis."""
        analysis = AIAnalysis(
            decision=AIDecision.EXECUTE_TRADE,
            confidence=0.8,
            reasoning="Good signal",
            risk_assessment="Low risk"
        )
        
        should_execute = await self.analyzer.should_execute_trade(analysis)
        assert should_execute is True
        
    @pytest.mark.asyncio
    async def test_should_execute_trade_low_confidence(self):
        """Test trade execution decision with low confidence."""
        analysis = AIAnalysis(
            decision=AIDecision.EXECUTE_TRADE,
            confidence=0.5,  # Below threshold of 0.7
            reasoning="Weak signal",
            risk_assessment="High risk"
        )
        
        should_execute = await self.analyzer.should_execute_trade(analysis)
        assert should_execute is False
        
    @pytest.mark.asyncio
    async def test_should_execute_trade_rejected(self):
        """Test trade execution decision with rejected analysis."""
        analysis = AIAnalysis(
            decision=AIDecision.REJECT_TRADE,
            confidence=0.9,
            reasoning="Poor market conditions",
            risk_assessment="High risk"
        )
        
        should_execute = await self.analyzer.should_execute_trade(analysis)
        assert should_execute is False
        
    def test_get_model_info(self):
        """Test getting model information."""
        info = self.analyzer.get_model_info()
        
        assert info['model_name'] == 'gemini-2.5-flash'
        assert info['temperature'] == 0.7
        assert info['max_tokens'] == 1000
        assert info['risk_tolerance'] == 0.6
        assert info['min_confidence_threshold'] == 0.7
        assert info['initialized'] is False  # Model not initialized in test
        
    @pytest.mark.asyncio
    async def test_analyze_signal_no_model(self):
        """Test signal analysis when model is not initialized."""
        signal_data = {
            'text': 'CALL EURUSD 5M $10',
            'asset': 'EURUSD'
        }
        
        with pytest.raises(RuntimeError, match="AI model not initialized"):
            await self.analyzer.analyze_signal(signal_data)
            
    @pytest.mark.asyncio 
    async def test_analyze_market_sentiment_empty_signals(self):
        """Test market sentiment analysis with empty signals."""
        result = await self.analyzer.analyze_market_sentiment([])
        
        assert result['sentiment'] == 'neutral'
        assert result['confidence'] == 0.0


if __name__ == '__main__':
    pytest.main([__file__])
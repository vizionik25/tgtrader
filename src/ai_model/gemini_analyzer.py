"""
AI Model integration for Gemini 2.5 Flash.

This module handles the integration with Google's Gemini 2.5 Flash model
for analyzing trading signals and making trading decisions.
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum
import json

try:
    import google.generativeai as genai
except ImportError:
    genai = None

from src.config.config_manager import ConfigManager


class AIDecision(Enum):
    """AI trading decisions."""
    EXECUTE_TRADE = "execute"
    REJECT_TRADE = "reject"
    ANALYZE_FURTHER = "analyze"
    INSUFFICIENT_DATA = "insufficient"


@dataclass
class AIAnalysis:
    """AI analysis result for a trading signal."""
    decision: AIDecision
    confidence: float  # 0.0 to 1.0
    reasoning: str
    risk_assessment: str
    suggested_amount: Optional[float] = None
    suggested_expiry: Optional[int] = None
    market_context: Optional[str] = None


class GeminiAIAnalyzer:
    """
    AI analyzer using Google's Gemini 2.5 Flash model.
    
    This class provides intelligent analysis of trading signals,
    market conditions, and risk assessment using AI.
    """
    
    def __init__(self, config: ConfigManager):
        """Initialize Gemini AI analyzer."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.model = None
        self.api_key = None
        
        # Get AI configuration
        self.ai_config = config.get('ai', {})
        self.model_name = self.ai_config.get('model', 'gemini-2.5-flash')
        self.temperature = self.ai_config.get('temperature', 0.7)
        self.max_tokens = self.ai_config.get('max_tokens', 1000)
        
        # Trading-specific settings
        self.risk_tolerance = config.risk_management.get('ai_risk_tolerance', 0.6)
        self.min_confidence_threshold = self.ai_config.get('min_confidence', 0.7)
        
    async def initialize(self, api_key: str):
        """Initialize the Gemini AI model with API key."""
        if not genai:
            raise RuntimeError("google-generativeai package not installed. Run: uv add google-generativeai")
            
        try:
            self.api_key = api_key
            genai.configure(api_key=api_key)
            
            # Initialize the model
            self.model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=self.max_tokens,
                )
            )
            
            # Test the model with a simple query
            await self._test_model()
            
            self.logger.info(f"Gemini AI model {self.model_name} initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini AI: {e}")
            raise
            
    async def _test_model(self):
        """Test the AI model with a simple query."""
        try:
            response = await asyncio.to_thread(
                self.model.generate_content,
                "Respond with 'OK' if you can analyze trading signals."
            )
            
            if not response or not response.text:
                raise ValueError("Model test failed - no response")
                
            self.logger.debug(f"Model test response: {response.text}")
            
        except Exception as e:
            raise RuntimeError(f"Model test failed: {e}")
            
    async def analyze_signal(self, signal_data: Dict[str, Any], market_data: Optional[Dict[str, Any]] = None) -> AIAnalysis:
        """
        Analyze a trading signal using AI.
        
        Args:
            signal_data: The trading signal to analyze
            market_data: Optional market context data
            
        Returns:
            AIAnalysis with decision and reasoning
        """
        if not self.model:
            raise RuntimeError("AI model not initialized")
            
        try:
            # Prepare the analysis prompt
            prompt = self._create_analysis_prompt(signal_data, market_data)
            
            # Get AI response
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt
            )
            
            if not response or not response.text:
                return AIAnalysis(
                    decision=AIDecision.INSUFFICIENT_DATA,
                    confidence=0.0,
                    reasoning="No response from AI model",
                    risk_assessment="Cannot assess risk without AI response"
                )
                
            # Parse the AI response
            analysis = self._parse_ai_response(response.text)
            
            self.logger.info(f"AI analysis complete: {analysis.decision.value} (confidence: {analysis.confidence:.2f})")
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error in AI analysis: {e}")
            return AIAnalysis(
                decision=AIDecision.INSUFFICIENT_DATA,
                confidence=0.0,
                reasoning=f"Analysis failed: {str(e)}",
                risk_assessment="High risk due to analysis failure"
            )
            
    def _create_analysis_prompt(self, signal_data: Dict[str, Any], market_data: Optional[Dict[str, Any]] = None) -> str:
        """Create a comprehensive prompt for AI analysis."""
        
        signal_text = signal_data.get('text', '')
        asset = signal_data.get('asset', 'Unknown')
        signal_type = signal_data.get('signal_type', 'Unknown')
        timestamp = signal_data.get('timestamp', 'Unknown')
        
        prompt = f"""
You are an expert trading analyst. Analyze this trading signal and provide a JSON response.

TRADING SIGNAL:
- Text: "{signal_text}"
- Asset: {asset}
- Signal Type: {signal_type}
- Timestamp: {timestamp}

MARKET CONTEXT:
{json.dumps(market_data, indent=2) if market_data else "No additional market data provided"}

ANALYSIS REQUIREMENTS:
1. Determine if this is a valid trading signal
2. Assess the quality and reliability of the signal
3. Evaluate market conditions and timing
4. Consider risk factors
5. Provide a trading recommendation

RESPONSE FORMAT (JSON only):
{{
    "decision": "execute|reject|analyze|insufficient",
    "confidence": 0.85,
    "reasoning": "Clear explanation of your decision",
    "risk_assessment": "Assessment of potential risks",
    "suggested_amount": 10.0,
    "suggested_expiry": 5,
    "market_context": "Current market conditions analysis"
}}

DECISION CRITERIA:
- "execute": High confidence signal with good risk/reward
- "reject": Poor signal quality or high risk
- "analyze": Need more information
- "insufficient": Cannot determine from available data

Confidence should be 0.0 to 1.0 where:
- 0.9-1.0: Extremely confident
- 0.7-0.9: High confidence  
- 0.5-0.7: Moderate confidence
- 0.3-0.5: Low confidence
- 0.0-0.3: Very low confidence

Current risk tolerance: {self.risk_tolerance}
Minimum confidence threshold: {self.min_confidence_threshold}

Provide ONLY the JSON response, no additional text.
"""
        
        return prompt.strip()
        
    def _parse_ai_response(self, response_text: str) -> AIAnalysis:
        """Parse the AI response into an AIAnalysis object."""
        try:
            # Extract JSON from response (in case there's extra text)
            response_text = response_text.strip()
            
            # Find JSON content
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON found in response")
                
            json_text = response_text[start_idx:end_idx]
            data = json.loads(json_text)
            
            # Map decision string to enum
            decision_map = {
                'execute': AIDecision.EXECUTE_TRADE,
                'reject': AIDecision.REJECT_TRADE,
                'analyze': AIDecision.ANALYZE_FURTHER,
                'insufficient': AIDecision.INSUFFICIENT_DATA
            }
            
            decision = decision_map.get(data.get('decision', 'insufficient'), AIDecision.INSUFFICIENT_DATA)
            confidence = float(data.get('confidence', 0.0))
            reasoning = data.get('reasoning', 'No reasoning provided')
            risk_assessment = data.get('risk_assessment', 'No risk assessment provided')
            
            # Optional fields
            suggested_amount = data.get('suggested_amount')
            suggested_expiry = data.get('suggested_expiry')
            market_context = data.get('market_context')
            
            # Validate confidence range
            confidence = max(0.0, min(1.0, confidence))
            
            return AIAnalysis(
                decision=decision,
                confidence=confidence,
                reasoning=reasoning,
                risk_assessment=risk_assessment,
                suggested_amount=suggested_amount,
                suggested_expiry=suggested_expiry,
                market_context=market_context
            )
            
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            self.logger.error(f"Failed to parse AI response: {e}")
            self.logger.debug(f"Raw response: {response_text}")
            
            # Fallback: try to extract some information from text
            return self._fallback_parse(response_text)
            
    def _fallback_parse(self, response_text: str) -> AIAnalysis:
        """Fallback parsing when JSON parsing fails."""
        response_lower = response_text.lower()
        
        # Try to extract decision
        if 'execute' in response_lower and 'reject' not in response_lower:
            decision = AIDecision.EXECUTE_TRADE
            confidence = 0.5  # Default moderate confidence
        elif 'reject' in response_lower:
            decision = AIDecision.REJECT_TRADE
            confidence = 0.6
        else:
            decision = AIDecision.INSUFFICIENT_DATA
            confidence = 0.0
            
        return AIAnalysis(
            decision=decision,
            confidence=confidence,
            reasoning=f"Fallback parsing of response: {response_text[:200]}...",
            risk_assessment="Risk assessment unavailable due to parsing error"
        )
        
    async def analyze_market_sentiment(self, recent_signals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze overall market sentiment from recent signals."""
        if not self.model or not recent_signals:
            return {"sentiment": "neutral", "confidence": 0.0}
            
        try:
            # Prepare sentiment analysis prompt
            signals_summary = "\n".join([
                f"- {signal.get('text', '')} ({signal.get('timestamp', '')})"
                for signal in recent_signals[-10:]  # Last 10 signals
            ])
            
            prompt = f"""
Analyze the market sentiment from these recent trading signals:

{signals_summary}

Provide a JSON response with:
{{
    "sentiment": "bullish|bearish|neutral",
    "confidence": 0.75,
    "reasoning": "Explanation of sentiment analysis",
    "trend_strength": "weak|moderate|strong"
}}
"""
            
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt
            )
            
            if response and response.text:
                try:
                    # Extract JSON from response
                    start_idx = response.text.find('{')
                    end_idx = response.text.rfind('}') + 1
                    
                    if start_idx != -1 and end_idx > 0:
                        json_text = response.text[start_idx:end_idx]
                        return json.loads(json_text)
                except json.JSONDecodeError:
                    pass
                    
        except Exception as e:
            self.logger.error(f"Error in sentiment analysis: {e}")
            
        return {"sentiment": "neutral", "confidence": 0.0, "reasoning": "Analysis failed"}
        
    async def should_execute_trade(self, analysis: AIAnalysis) -> bool:
        """
        Determine if a trade should be executed based on AI analysis.
        
        Args:
            analysis: The AI analysis result
            
        Returns:
            True if trade should be executed, False otherwise
        """
        # Check decision
        if analysis.decision != AIDecision.EXECUTE_TRADE:
            return False
            
        # Check confidence threshold
        if analysis.confidence < self.min_confidence_threshold:
            self.logger.info(f"Trade rejected: confidence {analysis.confidence:.2f} below threshold {self.min_confidence_threshold}")
            return False
            
        # Additional risk checks could be added here
        # For example, checking market volatility, recent loss streak, etc.
        
        return True
        
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current AI model."""
        return {
            "model_name": self.model_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "risk_tolerance": self.risk_tolerance,
            "min_confidence_threshold": self.min_confidence_threshold,
            "initialized": self.model is not None
        }
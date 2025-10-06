"""
Signal processor for parsing and validating trading signals from Telegram.
"""

import re
import logging
from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

from src.config.config_manager import ConfigManager


class SignalType(Enum):
    """Types of trading signals."""
    CALL = "CALL"
    PUT = "PUT"


class SignalStatus(Enum):
    """Status of trading signals."""
    PENDING = "PENDING"
    VALID = "VALID"
    INVALID = "INVALID"
    EXPIRED = "EXPIRED"


@dataclass
class TradingSignal:
    """Represents a parsed trading signal."""
    signal_id: str
    signal_type: SignalType
    asset: str
    expiry_time: int  # in minutes
    amount: float
    confidence: float
    timestamp: datetime
    raw_message: str
    status: SignalStatus = SignalStatus.PENDING
    
    def is_valid(self) -> bool:
        """Check if the signal is valid for trading."""
        return (
            self.status == SignalStatus.VALID and
            bool(self.asset) and
            self.signal_type is not None and
            self.expiry_time > 0 and
            self.amount > 0 and
            0 <= self.confidence <= 1
        )


class SignalProcessor:
    """Processes and validates trading signals from Telegram messages."""
    
    def __init__(self, config: ConfigManager):
        """Initialize signal processor."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Common signal patterns
        self.signal_patterns = [
            # Pattern 1: "CALL EURUSD 5M $10"
            r'(?P<type>CALL|PUT)\s+(?P<asset>[A-Z]{6})\s+(?P<expiry>\d+)M?\s+\$?(?P<amount>\d+(?:\.\d+)?)',
            
            # Pattern 2: "🔴 PUT GBPUSD 3 minutes - $5"
            r'[🔴🟢]?\s*(?P<type>CALL|PUT)\s+(?P<asset>[A-Z]{6})\s+(?P<expiry>\d+)\s*minutes?\s*-?\s*\$?(?P<amount>\d+(?:\.\d+)?)',
            
            # Pattern 3: "Signal: CALL on USDJPY for 1 minute with $15"
            r'Signal:\s*(?P<type>CALL|PUT)\s+on\s+(?P<asset>[A-Z]{6})\s+for\s+(?P<expiry>\d+)\s+minutes?\s+with\s+\$?(?P<amount>\d+(?:\.\d+)?)',
            
            # Pattern 4: "EURUSD CALL 2M 💰 Amount: $20"
            r'(?P<asset>[A-Z]{6})\s+(?P<type>CALL|PUT)\s+(?P<expiry>\d+)M?\s+💰?\s*Amount:\s*\$?(?P<amount>\d+(?:\.\d+)?)',
        ]
        
        # Confidence patterns
        self.confidence_patterns = [
            r'(?:confidence|conf|sure|accuracy):\s*(\d+)%',
            r'(\d+)%\s*(?:confidence|conf|sure|accuracy)',
            r'🎯\s*(\d+)%',
            r'✅\s*(\d+)%',
        ]
        
    def process_signal(self, message_data: Dict[str, Any]) -> Optional[TradingSignal]:
        """Process a raw telegram message into a trading signal."""
        try:
            message_text = message_data.get('text', '').strip()
            message_id = message_data.get('id', '')
            timestamp = datetime.fromtimestamp(message_data.get('timestamp', datetime.now().timestamp()))
            
            if not message_text:
                return None
                
            self.logger.debug(f"Processing message: {message_text}")
            
            # Parse the signal
            signal = self._parse_signal(message_text, message_id, timestamp)
            
            if signal:
                # Validate the signal
                signal.status = self._validate_signal(signal)
                self.logger.info(f"Processed signal: {signal.asset} {signal.signal_type.value} - Status: {signal.status.value}")
                
            return signal
            
        except Exception as e:
            self.logger.error(f"Error processing signal: {e}")
            return None
            
    def _parse_signal(self, message_text: str, message_id: str, timestamp: datetime) -> Optional[TradingSignal]:
        """Parse a trading signal from message text."""
        message_text = message_text.upper()
        
        # Try each pattern
        for pattern in self.signal_patterns:
            match = re.search(pattern, message_text, re.IGNORECASE | re.MULTILINE)
            if match:
                try:
                    signal_type = SignalType(match.group('type').upper())
                    asset = match.group('asset').upper()
                    expiry_time = int(match.group('expiry'))
                    amount = float(match.group('amount'))
                    
                    # Extract confidence if available
                    confidence = self._extract_confidence(message_text)
                    
                    return TradingSignal(
                        signal_id=f"{message_id}_{timestamp.timestamp()}",
                        signal_type=signal_type,
                        asset=asset,
                        expiry_time=expiry_time,
                        amount=amount,
                        confidence=confidence,
                        timestamp=timestamp,
                        raw_message=message_text
                    )
                    
                except (ValueError, KeyError) as e:
                    self.logger.warning(f"Error parsing signal match: {e}")
                    continue
                    
        self.logger.debug(f"No signal pattern matched for message: {message_text}")
        return None
        
    def _extract_confidence(self, message_text: str) -> float:
        """Extract confidence percentage from message text."""
        for pattern in self.confidence_patterns:
            match = re.search(pattern, message_text, re.IGNORECASE)
            if match:
                try:
                    confidence_pct = int(match.group(1))
                    return min(confidence_pct / 100.0, 1.0)
                except (ValueError, IndexError):
                    continue
                    
        # Default confidence if not specified
        return 0.75
        
    def _validate_signal(self, signal: TradingSignal) -> SignalStatus:
        """Validate a trading signal."""
        try:
            # Check basic requirements
            if not signal.asset or len(signal.asset) != 6:
                return SignalStatus.INVALID
                
            if signal.signal_type not in [SignalType.CALL, SignalType.PUT]:
                return SignalStatus.INVALID
                
            if signal.expiry_time <= 0 or signal.expiry_time > 60:  # Max 60 minutes
                return SignalStatus.INVALID
                
            if signal.amount <= 0:
                return SignalStatus.INVALID
                
            if not (0 <= signal.confidence <= 1):
                return SignalStatus.INVALID
                
            # Check if signal is too old (older than 5 minutes)
            age_minutes = (datetime.now() - signal.timestamp).total_seconds() / 60
            if age_minutes > 5:
                return SignalStatus.EXPIRED
                
            # Check supported assets (basic validation)
            supported_assets = [
                'EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'USDCAD',
                'EURGBP', 'EURJPY', 'GBPJPY', 'AUDCAD', 'AUDCHF', 'AUDJPY',
                'CADCHF', 'CADJPY', 'CHFJPY', 'EURAUD', 'EURCAD', 'EURCHF',
                'EURNZD', 'GBPAUD', 'GBPCAD', 'GBPCHF', 'GBPNZD', 'NZDCAD',
                'NZDCHF', 'NZDJPY', 'NZDUSD'
            ]
            
            if signal.asset not in supported_assets:
                self.logger.warning(f"Unsupported asset: {signal.asset}")
                return SignalStatus.INVALID
                
            return SignalStatus.VALID
            
        except Exception as e:
            self.logger.error(f"Error validating signal: {e}")
            return SignalStatus.INVALID
"""
Enhanced signal processor for real Telegram trading signals.
Handles actual formats from trading channels like OTC AI Navigator Pro, OTC Pro Trading Robot, etc.
"""

import re
import logging
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Optional, Any

from src.config.config_manager import ConfigManager


class SignalType(Enum):
    """Types of trading signals."""
    CALL = "CALL"
    PUT = "PUT"


class SignalStatus(Enum):
    """Status of signal validation."""
    VALID = "VALID"
    INVALID = "INVALID"
    EXPIRED = "EXPIRED"


@dataclass
class TradingSignal:
    """Enhanced trading signal with real channel data."""
    signal_id: str
    asset: str
    signal_type: SignalType
    amount: float
    expiry_time: int  # minutes
    confidence: float
    timestamp: datetime
    raw_message: str
    source_channel: Optional[str] = None
    price: Optional[float] = None
    signal_source_type: str = "unknown"
    
    def is_valid(self) -> bool:
        """Check if signal is valid for trading."""
        return (
            bool(self.asset) and 
            bool(self.signal_type) and 
            self.amount > 0 and 
            self.expiry_time > 0 and
            self.confidence >= 0.5
        )
    
    def is_expired(self, timeout_minutes: int = 10) -> bool:
        """Check if signal has expired."""
        age_minutes = (datetime.now() - self.timestamp).total_seconds() / 60
        return age_minutes > timeout_minutes


class SignalProcessor:
    """Enhanced signal processor for real Telegram channel formats."""
    
    def __init__(self, config: ConfigManager):
        """Initialize signal processor with real channel patterns."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Get configuration safely
        signal_config = config.get('signal_processing') or {}
        self.min_confidence = signal_config.get('min_confidence', 0.75)
        self.timeout_minutes = signal_config.get('signal_timeout_minutes', 10)
        self.require_all_fields = signal_config.get('require_all_fields', True)
        self.asset_mapping = signal_config.get('asset_mapping') or {}
        
        trading_config = config.get('trading') or {}
        self.default_amount = trading_config.get('default_amount', 1.0)
        self.allowed_assets = trading_config.get('allowed_assets') or []
        
        # Real signal patterns from actual channels
        self.patterns = {
            # Currency pair patterns (multiple real formats)
            'pair_standard': r'Currency Pair:\s*([A-Z]{3}/[A-Z]{3})\s*OTC',
            'pair_flags': r'🇦🇺([A-Z]{3})/🇨🇦([A-Z]{3})\s*OTC',
            'pair_simple': r'Pair:\s*([A-Z]{3}/[A-Z]{3})',
            'pair_emoji_format': r'🇪🇺([A-Z]{3})/🇬🇧([A-Z]{3})\s*OTC',
            'pair_basic': r'\b([A-Z]{6}_?(?:otc|OTC)?)\b',
            
            # Direction patterns from real channels
            'direction_open': r'Trade Signal:\s*OPEN\s+(SELL|BUY)',
            'direction_simple': r'Direction:\s*(CALL|PUT|BUY|SELL)',
            'direction_option': r'OPTION\s+(BUY|SELL)',
            'direction_basic': r'\b(CALL|PUT|BUY|SELL)\b',
            
            # Time patterns from real signals
            'timeframe_minutes': r'Timeframe:\s*(\d+)\s*minutes?',
            'expiration_time': r'Expiration time:\s*(\d+)\s*minutes?',
            'time_simple': r'Time:\s*(\d+)M',
            'time_m_format': r'(\d+)M(?:IN)?',
            
            # Amount patterns
            'amount_dollar': r'Amount:\s*\$(\d+(?:\.\d+)?)',
            'amount_bet': r'\(x(\d+)\s*BET\)',
            'amount_simple': r'\$(\d+(?:\.\d+)?)',
            
            # Confidence/Accuracy patterns
            'accuracy': r'Predicted Signal Accuracy:\s*(\d+)%',
            'confidence': r'Confidence:\s*(\d+)%',
            
            # Price patterns
            'opening_price': r'Opening price:\s*([\d.]+)',
            'price_level': r'Price:\s*([\d.]+)',
        }
    
    def process_signal(self, message_data: Dict[str, Any]) -> Optional[TradingSignal]:
        """Process a message and extract trading signal."""
        try:
            message_text = message_data.get('text', '')
            message_id = message_data.get('id', str(datetime.now().timestamp()))
            timestamp = datetime.fromtimestamp(message_data.get('timestamp', datetime.now().timestamp()))
            
            if not message_text:
                return None
            
            # Check if message contains trading signal keywords
            if not self._is_trading_signal(message_text):
                return None
            
            # Extract signal information
            signal_info = self._extract_signal_info(message_text)
            
            if not signal_info['asset'] or not signal_info['direction']:
                self.logger.debug(f"Incomplete signal: missing asset or direction")
                return None
            
            # Apply asset mapping
            mapped_asset = self._map_asset(signal_info['asset'])
            if not mapped_asset:
                self.logger.debug(f"Asset not in allowed list: {signal_info['asset']}")
                return None
            
            # Set defaults for missing values
            amount = signal_info['amount'] or self.default_amount
            expiry_time = signal_info['expiry_minutes'] or 5  # Default 5 minutes
            confidence = signal_info['confidence'] or 0.8  # Default confidence
            
            # Create trading signal
            signal = TradingSignal(
                signal_id=message_id,
                asset=mapped_asset,
                signal_type=SignalType(signal_info['direction']),
                amount=amount,
                expiry_time=expiry_time,
                confidence=confidence,
                timestamp=timestamp,
                raw_message=message_text,
                source_channel=message_data.get('chat_title', 'unknown'),
                price=signal_info.get('price'),
                signal_source_type=signal_info.get('signal_type', 'unknown')
            )
            
            # Validate signal
            if self._validate_signal(signal):
                self.logger.info(f"Valid signal extracted: {signal.signal_type.value} {signal.asset}")
                return signal
            else:
                self.logger.warning(f"Signal validation failed for {signal.asset} - checking validation details")
                # Debug validation failure
                self._debug_validation_failure(signal)
                return None
                
        except Exception as e:
            self.logger.error(f"Error processing signal: {e}")
            return None
    
    def _is_trading_signal(self, text: str) -> bool:
        """Check if message contains trading signal indicators."""
        signal_keywords = [
            'Trade Signal', 'SIGNAL', 'CALL', 'PUT', 'BUY', 'SELL',
            'Currency Pair', 'Timeframe', 'Expiration', 'OTC',
            '🚀', '📈', '📉', '🎯', '⏳'
        ]
        
        text_upper = text.upper()
        return any(keyword.upper() in text_upper for keyword in signal_keywords)
    
    def _extract_signal_info(self, signal_text: str) -> Dict[str, Any]:
        """Extract detailed signal information from text."""
        result = {
            'asset': None,
            'direction': None,
            'expiry_minutes': None,
            'amount': None,
            'confidence': None,
            'price': None,
            'signal_type': 'unknown'
        }
        
        # Determine signal type
        if "OTC AI Navigator Pro" in signal_text:
            result['signal_type'] = 'ai_navigator'
        elif "Safe OPTION" in signal_text or "Pro Trading Robot" in signal_text:
            result['signal_type'] = 'otc_pro_robot'
        elif "SIGNAL ALERT" in signal_text:
            result['signal_type'] = 'simple_alert'
        
        # Extract currency pair
        for pattern_name, pattern in self.patterns.items():
            if 'pair' in pattern_name:
                match = re.search(pattern, signal_text, re.IGNORECASE)
                if match:
                    if pattern_name == 'pair_flags':
                        # Handle flag format: 🇦🇺AUD/🇨🇦CAD
                        asset = f"{match.group(1)}{match.group(2)}_otc"
                    elif pattern_name == 'pair_basic':
                        # Handle basic format: EURUSD_otc
                        asset = match.group(1)
                        if not asset.endswith('_otc') and not asset.endswith('_OTC'):
                            asset += '_otc'
                    else:
                        # Handle standard format: GBP/AUD or EUR/USD
                        pair = match.group(1).replace('/', '').replace(' ', '')
                        asset = f"{pair}_otc"
                    result['asset'] = asset.upper()
                    break
        
        # Extract direction
        for pattern_name, pattern in self.patterns.items():
            if 'direction' in pattern_name:
                match = re.search(pattern, signal_text, re.IGNORECASE)
                if match:
                    direction_raw = match.group(1).upper()
                    if direction_raw in ['BUY', 'CALL']:
                        result['direction'] = 'CALL'
                    elif direction_raw in ['SELL', 'PUT']:
                        result['direction'] = 'PUT'
                    break
        
        # Extract timeframe
        for pattern_name, pattern in self.patterns.items():
            if 'time' in pattern_name or 'expiration' in pattern_name:
                match = re.search(pattern, signal_text, re.IGNORECASE)
                if match:
                    result['expiry_minutes'] = int(match.group(1))
                    break
        
        # Extract amount
        for pattern_name, pattern in self.patterns.items():
            if 'amount' in pattern_name:
                match = re.search(pattern, signal_text, re.IGNORECASE)
                if match:
                    if pattern_name == 'amount_bet':
                        # x2 BET means 2x multiplier
                        result['amount'] = float(match.group(1))
                    else:
                        result['amount'] = float(match.group(1))
                    break
        
        # Extract confidence/accuracy
        for pattern_name in ['accuracy', 'confidence']:
            if pattern_name in self.patterns:
                match = re.search(self.patterns[pattern_name], signal_text)
                if match:
                    result['confidence'] = float(match.group(1)) / 100.0
                    break
        
        # Extract price
        for pattern_name in ['opening_price', 'price_level']:
            if pattern_name in self.patterns:
                match = re.search(self.patterns[pattern_name], signal_text)
                if match:
                    result['price'] = float(match.group(1))
                    break
        
        return result
    
    def _map_asset(self, asset: str) -> Optional[str]:
        """Map signal asset to PocketOption asset format."""
        if not asset:
            return None
        
        # Check direct mapping first
        if asset in self.asset_mapping:
            mapped = self.asset_mapping[asset]
        else:
            mapped = asset
        
        # Normalize case and ensure OTC suffix
        mapped = mapped.upper()
        if not mapped.endswith('_OTC'):
            if mapped.endswith('_otc'):
                mapped = mapped.replace('_otc', '_OTC')
            else:
                mapped += '_otc'
        
        # Convert to lowercase otc for consistency with config
        mapped = mapped.replace('_OTC', '_otc')
        
        # Check if asset is allowed (case insensitive)
        if self.allowed_assets:
            allowed_upper = [asset.upper() for asset in self.allowed_assets]
            if mapped.upper() not in allowed_upper:
                self.logger.debug(f"Asset {mapped} not in allowed list: {self.allowed_assets}")
                return None
        
        return mapped
    
    def _validate_signal(self, signal: TradingSignal) -> bool:
        """Validate trading signal."""
        try:
            # Check if signal is expired
            if signal.is_expired(self.timeout_minutes):
                self.logger.debug(f"Signal expired: {signal.signal_id}")
                return False
            
            # Check required fields
            if self.require_all_fields:
                if not all([signal.asset, signal.signal_type, signal.amount, signal.expiry_time]):
                    self.logger.debug(f"Missing required fields")
                    return False
            
            # Check minimum confidence
            if signal.confidence < self.min_confidence:
                self.logger.debug(f"Confidence too low: {signal.confidence}")
                return False
            
            # Check amount limits
            trading_config = self.config.get('trading') or {}
            min_amount = trading_config.get('min_amount', 1.0)
            max_amount = trading_config.get('max_amount', 100.0)
            
            if signal.amount < min_amount or signal.amount > max_amount:
                self.logger.debug(f"Amount out of range: {signal.amount}")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating signal: {e}")
            return False
    
    def _debug_validation_failure(self, signal: TradingSignal) -> None:
        """Debug why signal validation failed."""
        print(f"🔍 VALIDATION DEBUG for {signal.asset}:")
        print(f"   Expired: {signal.is_expired(self.timeout_minutes)}")
        print(f"   Required fields: asset={bool(signal.asset)}, type={bool(signal.signal_type)}, amount={signal.amount > 0}, expiry={signal.expiry_time > 0}")
        print(f"   Confidence: {signal.confidence} >= {self.min_confidence} ? {signal.confidence >= self.min_confidence}")
        
        trading_config = self.config.get('trading') or {}
        min_amount = trading_config.get('min_amount', 1.0)
        max_amount = trading_config.get('max_amount', 100.0)
        print(f"   Amount range: {min_amount} <= {signal.amount} <= {max_amount} ? {min_amount <= signal.amount <= max_amount}")
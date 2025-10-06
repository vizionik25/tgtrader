"""
Signal format analysis and testing.
This helps us understand and define the signal data format.
"""

import re
from datetime import datetime
from typing import Dict, List, Optional

# Common signal formats we might encounter
SAMPLE_SIGNALS = [
    # Format 1: Simple emoji format
    "🚀 EURUSD CALL 5M $10",
    "📈 GBPUSD PUT 1M $5",
    "⚡ USDJPY CALL 15M $20",
    
    # Format 2: More detailed format
    "Asset: EURUSD\nDirection: CALL\nTime: 5 minutes\nAmount: $10\nConfidence: High",
    
    # Format 3: Structured format
    "SIGNAL ALERT:\n📊 Pair: EUR/USD\n📈 Direction: BUY/CALL\n⏰ Expiry: 5M\n💰 Amount: $10\n🎯 Entry: NOW",
    
    # Format 4: Compact format
    "EURUSD ↗️ 5min $10",
    "GBPUSD ↘️ 1min $5",
    
    # Format 5: Channel-specific format
    "🔥 PREMIUM SIGNAL 🔥\nAsset: EURUSD_OTC\nAction: CALL\nExpiry: 5 minutes\nInvestment: $10\nTP: 85%\nSL: -100%",
]

class SignalAnalyzer:
    """Analyze different signal formats to understand patterns."""
    
    def __init__(self):
        # Common patterns for signal extraction
        self.patterns = {
            # Asset patterns
            'asset_simple': r'([A-Z]{6}(?:_otc|_OTC)?)',  # EURUSD, EURUSD_otc
            'asset_slash': r'([A-Z]{3}/[A-Z]{3})',        # EUR/USD
            'asset_pair': r'Pair:\s*([A-Z]{3}[/\s]*[A-Z]{3})',  # Pair: EUR/USD
            
            # Direction patterns  
            'direction_simple': r'\b(CALL|PUT|BUY|SELL)\b',
            'direction_arrow': r'(↗️|↘️|📈|📉)',
            'direction_action': r'Action:\s*(CALL|PUT|BUY|SELL)',
            
            # Time/Expiry patterns
            'time_m': r'(\d+)M(?:IN)?',                   # 5M, 5MIN
            'time_minutes': r'(\d+)\s*minutes?',          # 5 minutes
            'expiry': r'Expiry:\s*(\d+)\s*(?:M|minutes?)', # Expiry: 5M
            
            # Amount patterns
            'amount_dollar': r'\$(\d+(?:\.\d+)?)',        # $10, $10.50
            'amount_investment': r'Investment:\s*\$(\d+(?:\.\d+)?)',  # Investment: $10
            'amount_field': r'Amount:\s*\$(\d+(?:\.\d+)?)',  # Amount: $10
        }
    
    def analyze_signal(self, signal_text: str) -> Dict:
        """Analyze a signal text and extract information."""
        result = {
            'original_text': signal_text,
            'asset': None,
            'direction': None,
            'expiry_minutes': None,
            'amount': None,
            'confidence': 0.0,
            'matches': {}
        }
        
        text_upper = signal_text.upper()
        
        # Try to extract asset
        for pattern_name, pattern in self.patterns.items():
            if 'asset' in pattern_name:
                match = re.search(pattern, text_upper)
                if match:
                    asset = match.group(1).replace('/', '').replace(' ', '')
                    if '_OTC' not in asset.upper() and not asset.endswith('_otc'):
                        asset += '_otc'  # Default to OTC pairs
                    result['asset'] = asset
                    result['matches'][pattern_name] = match.group(1)
                    break
        
        # Try to extract direction
        for pattern_name, pattern in self.patterns.items():
            if 'direction' in pattern_name:
                if pattern_name == 'direction_arrow':
                    if '↗️' in signal_text or '📈' in signal_text:
                        result['direction'] = 'CALL'
                        result['matches'][pattern_name] = 'UP_ARROW'
                    elif '↘️' in signal_text or '📉' in signal_text:
                        result['direction'] = 'PUT'
                        result['matches'][pattern_name] = 'DOWN_ARROW'
                else:
                    match = re.search(pattern, text_upper)
                    if match:
                        direction = match.group(1)
                        if direction in ['BUY', 'CALL']:
                            result['direction'] = 'CALL'
                        elif direction in ['SELL', 'PUT']:
                            result['direction'] = 'PUT'
                        result['matches'][pattern_name] = direction
                        break
        
        # Try to extract expiry time
        for pattern_name, pattern in self.patterns.items():
            if 'time' in pattern_name or 'expiry' in pattern_name:
                match = re.search(pattern, text_upper)
                if match:
                    result['expiry_minutes'] = int(match.group(1))
                    result['matches'][pattern_name] = match.group(1)
                    break
        
        # Try to extract amount
        for pattern_name, pattern in self.patterns.items():
            if 'amount' in pattern_name:
                match = re.search(pattern, signal_text)
                if match:
                    result['amount'] = float(match.group(1))
                    result['matches'][pattern_name] = match.group(1)
                    break
        
        # Calculate confidence based on how many fields we extracted
        fields_found = sum(1 for field in ['asset', 'direction', 'expiry_minutes', 'amount'] 
                          if result[field] is not None)
        result['confidence'] = fields_found / 4.0  # 4 required fields
        
        return result

def test_signal_analysis():
    """Test signal analysis with sample signals."""
    analyzer = SignalAnalyzer()
    
    print("🔍 SIGNAL FORMAT ANALYSIS")
    print("=" * 50)
    
    for i, signal in enumerate(SAMPLE_SIGNALS, 1):
        print(f"\n📨 Sample Signal {i}:")
        print(f"Text: {signal}")
        
        result = analyzer.analyze_signal(signal)
        
        print(f"✅ Extracted:")
        print(f"   Asset: {result['asset']}")
        print(f"   Direction: {result['direction']}")
        print(f"   Expiry: {result['expiry_minutes']} minutes")
        print(f"   Amount: ${result['amount']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        
        if result['confidence'] >= 0.75:
            print(f"   Status: ✅ VALID SIGNAL")
        else:
            print(f"   Status: ❌ INCOMPLETE SIGNAL")

if __name__ == "__main__":
    test_signal_analysis()
"""
Real signal format analysis based on actual Telegram channels.
"""

# Real signals from actual channels
REAL_SIGNALS = [
    # OTC AI Navigator Pro format
    """🌐 OTC AI Navigator Pro - Trade Signal!
🎯 Currency Pair: GBP/AUD OTC 
📉Price:  2.01345
🟢 Trade Signal:  OPEN SELL
⏳ Timeframe:  5 minutes
🔮 Predicted Signal Accuracy:  81%""",
    
    # OTC Pro Trading Robot format  
    """📈 Result: Safe OPTION  BUY 🟢⬆️ (x2 BET)
🇦🇺AUD/🇨🇦CAD OTC 
Opening price: 0.94946📊
Expiration time: 3 minutes ⏰""",
    
    # Another potential format
    """🚀 SIGNAL ALERT
Pair: EUR/USD OTC
Direction: CALL
Time: 5M
Amount: $10""",
]

import re
from datetime import datetime
from typing import Dict, Optional

class RealSignalAnalyzer:
    """Analyze real signal formats from actual Telegram channels."""
    
    def __init__(self):
        self.patterns = {
            # Currency pair patterns (multiple formats)
            'pair_standard': r'Currency Pair:\s*([A-Z]{3}/[A-Z]{3})\s*OTC',
            'pair_flags': r'🇦🇺([A-Z]{3})/🇨🇦([A-Z]{3})\s*OTC',
            'pair_simple': r'Pair:\s*([A-Z]{3}/[A-Z]{3})',
            'pair_emoji_format': r'🇪🇺([A-Z]{3})/🇬🇧([A-Z]{3})\s*OTC',
            
            # Direction patterns
            'direction_open': r'Trade Signal:\s*OPEN\s+(SELL|BUY)',
            'direction_simple': r'Direction:\s*(CALL|PUT|BUY|SELL)',
            'direction_option': r'OPTION\s+(BUY|SELL)',
            
            # Time patterns
            'timeframe_minutes': r'Timeframe:\s*(\d+)\s*minutes?',
            'expiration_time': r'Expiration time:\s*(\d+)\s*minutes?',
            'time_simple': r'Time:\s*(\d+)M',
            
            # Amount patterns
            'amount_dollar': r'Amount:\s*\$(\d+(?:\.\d+)?)',
            'amount_bet': r'\(x(\d+)\s*BET\)',
            
            # Accuracy/Confidence
            'accuracy': r'Predicted Signal Accuracy:\s*(\d+)%',
            
            # Price patterns
            'opening_price': r'Opening price:\s*([\d.]+)',
            'price_level': r'Price:\s*([\d.]+)',
        }
    
    def analyze_real_signal(self, signal_text: str) -> Dict:
        """Analyze real signal format and extract trading information."""
        result = {
            'original_text': signal_text,
            'asset': None,
            'direction': None,
            'expiry_minutes': None,
            'amount': None,
            'confidence': 0.0,
            'price': None,
            'signal_type': 'unknown',
            'matches': {}
        }
        
        # Determine signal type
        if "OTC AI Navigator Pro" in signal_text:
            result['signal_type'] = 'ai_navigator'
        elif "Safe OPTION" in signal_text:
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
                    else:
                        # Handle standard format: GBP/AUD or EUR/USD
                        pair = match.group(1).replace('/', '')
                        asset = f"{pair}_otc"
                    result['asset'] = asset
                    result['matches'][pattern_name] = match.group(0)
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
                    result['matches'][pattern_name] = direction_raw
                    break
        
        # Extract timeframe
        for pattern_name, pattern in self.patterns.items():
            if 'time' in pattern_name or 'expiration' in pattern_name:
                match = re.search(pattern, signal_text, re.IGNORECASE)
                if match:
                    result['expiry_minutes'] = int(match.group(1))
                    result['matches'][pattern_name] = match.group(1)
                    break
        
        # Extract amount
        for pattern_name, pattern in self.patterns.items():
            if 'amount' in pattern_name:
                match = re.search(pattern, signal_text, re.IGNORECASE)
                if match:
                    if pattern_name == 'amount_bet':
                        # x2 BET means 2x multiplier, assume base amount
                        result['amount'] = float(match.group(1)) * 1.0  # Base $1
                    else:
                        result['amount'] = float(match.group(1))
                    result['matches'][pattern_name] = match.group(1)
                    break
        
        # Extract confidence/accuracy
        accuracy_match = re.search(self.patterns['accuracy'], signal_text)
        if accuracy_match:
            result['confidence'] = float(accuracy_match.group(1)) / 100.0
            result['matches']['accuracy'] = accuracy_match.group(1)
        
        # Extract price
        for pattern_name in ['opening_price', 'price_level']:
            if pattern_name in self.patterns:
                match = re.search(self.patterns[pattern_name], signal_text)
                if match:
                    result['price'] = float(match.group(1))
                    result['matches'][pattern_name] = match.group(1)
                    break
        
        # Calculate overall confidence if not explicitly provided
        if result['confidence'] == 0.0:
            fields_found = sum(1 for field in ['asset', 'direction', 'expiry_minutes'] 
                              if result[field] is not None)
            result['confidence'] = fields_found / 3.0  # 3 required fields
        
        # Set default amount if not found
        if result['amount'] is None and result['asset'] and result['direction']:
            result['amount'] = 1.0  # Default amount
        
        return result

def test_real_signals():
    """Test with real signal formats."""
    analyzer = RealSignalAnalyzer()
    
    print("🔍 REAL SIGNAL FORMAT ANALYSIS")
    print("=" * 60)
    
    for i, signal in enumerate(REAL_SIGNALS, 1):
        print(f"\n📨 Real Signal {i}:")
        print("─" * 40)
        print(signal)
        print("─" * 40)
        
        result = analyzer.analyze_real_signal(signal)
        
        print(f"✅ Extracted:")
        print(f"   Signal Type: {result['signal_type']}")
        print(f"   Asset: {result['asset']}")
        print(f"   Direction: {result['direction']}")
        print(f"   Expiry: {result['expiry_minutes']} minutes")
        print(f"   Amount: ${result['amount']}")
        print(f"   Price: {result['price']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        print(f"   Matches: {result['matches']}")
        
        # Check if signal is tradeable
        required_fields = ['asset', 'direction', 'expiry_minutes']
        valid = all(result[field] is not None for field in required_fields)
        
        if valid and result['confidence'] >= 0.6:
            print(f"   Status: ✅ TRADEABLE SIGNAL")
        else:
            print(f"   Status: ❌ INCOMPLETE SIGNAL")

if __name__ == "__main__":
    test_real_signals()
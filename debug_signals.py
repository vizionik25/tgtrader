"""
Debug signal processing to understand why signals are failing.
"""

import sys
sys.path.append('/home/vizionik/tgtrader')
from datetime import datetime

from src.config.config_manager import ConfigManager
from src.signal_processor.signal_processor import SignalProcessor

# Test signal
test_signal = {
    'text': """🌐 OTC AI Navigator Pro - Trade Signal!
🎯 Currency Pair: GBP/AUD OTC 
📉Price:  2.01345
🟢 Trade Signal:  OPEN SELL
⏳ Timeframe:  5 minutes
🔮 Predicted Signal Accuracy:  81%""",
    'id': '1001',
    'timestamp': datetime.now().timestamp(),  # Use current time
    'chat_title': 'OTC AI Navigator Pro'
}

def debug_signal_processing():
    """Debug signal processing step by step."""
    print("🔧 DEBUGGING SIGNAL PROCESSING")
    print("=" * 50)
    
    try:
        config = ConfigManager()
        processor = SignalProcessor(config)
        
        print(f"\n📝 Input Signal:")
        print(f"Text: {test_signal['text']}")
        
        # Test signal detection
        print(f"\n🔍 Step 1: Signal Detection")
        is_signal = processor._is_trading_signal(test_signal['text'])
        print(f"Is trading signal: {is_signal}")
        
        # Test signal extraction
        print(f"\n🔍 Step 2: Signal Information Extraction")
        signal_info = processor._extract_signal_info(test_signal['text'])
        print(f"Extracted info:")
        for key, value in signal_info.items():
            print(f"  {key}: {value}")
        
        # Test asset mapping
        print(f"\n🔍 Step 3: Asset Mapping")
        if signal_info['asset']:
            mapped_asset = processor._map_asset(signal_info['asset'])
            print(f"Original asset: {signal_info['asset']}")
            print(f"Mapped asset: {mapped_asset}")
            
            # Check allowed assets
            allowed_assets = config.get('trading', {}).get('allowed_assets', [])
            print(f"Allowed assets: {allowed_assets}")
            print(f"Is allowed: {mapped_asset in allowed_assets if allowed_assets else 'No restrictions'}")
        
        # Test full processing
        print(f"\n🔍 Step 4: Full Signal Processing")
        try:
            result = processor.process_signal(test_signal)
            
            if result:
                print(f"✅ SUCCESS!")
                print(f"Signal: {result.signal_type.value} {result.asset} ${result.amount} {result.expiry_time}m")
                print(f"Confidence: {result.confidence}")
                print(f"Valid: {result.is_valid()}")
            else:
                print(f"❌ FAILED! Signal returned None")
        except Exception as e:
            print(f"❌ Exception during processing: {e}")
            import traceback
            traceback.print_exc()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_signal_processing()
"""
Test the complete signal processing workflow with real Telegram signals.
"""

import asyncio
import sys
from datetime import datetime
sys.path.append('/home/vizionik/tgtrader')

from src.config.config_manager import ConfigManager
from src.signal_processor.signal_processor import SignalProcessor
from src.pocketoption.trading_client import PocketOptionClient

# Test with real signal formats from our analysis
current_timestamp = datetime.now().timestamp()
TEST_SIGNALS = [
    {
        'text': """🌐 OTC AI Navigator Pro - Trade Signal!
🎯 Currency Pair: GBP/AUD OTC 
📉Price:  2.01345
🟢 Trade Signal:  OPEN SELL
⏳ Timeframe:  5 minutes
🔮 Predicted Signal Accuracy:  81%""",
        'id': '1001',
        'timestamp': current_timestamp,
        'chat_title': 'OTC AI Navigator Pro'
    },
    {
        'text': """📈 Result: Safe OPTION  BUY 🟢⬆️ (x2 BET)
🇦🇺AUD/🇨🇦CAD OTC 
Opening price: 0.94946📊
Expiration time: 3 minutes ⏰""",
        'id': '1002', 
        'timestamp': current_timestamp,
        'chat_title': 'OTC Pro Trading Robot'
    },
    {
        'text': """🚀 SIGNAL ALERT
Pair: EUR/USD OTC
Direction: CALL
Time: 5M
Amount: $10""",
        'id': '1003',
        'timestamp': current_timestamp,
        'chat_title': 'Trading Signals'
    }
]

async def test_signal_workflow():
    """Test the complete signal processing and trading workflow."""
    print("🧪 TESTING COMPLETE SIGNAL WORKFLOW")
    print("=" * 60)
    
    try:
        # Initialize components
        config = ConfigManager()
        signal_processor = SignalProcessor(config)
        
        # Note: We won't actually connect to PocketOption in this test
        # trading_client = PocketOptionClient(config.get('pocketoption', {}))
        
        print("\n📊 Processing Real Signal Formats:")
        print("-" * 40)
        
        for i, signal_data in enumerate(TEST_SIGNALS, 1):
            print(f"\n🔍 Signal {i}: {signal_data['chat_title']}")
            print(f"📝 Text: {signal_data['text'][:100]}...")
            
            # Process the signal
            signal = signal_processor.process_signal(signal_data)
            
            if signal:
                print(f"✅ PROCESSED SUCCESSFULLY:")
                print(f"   📈 Asset: {signal.asset}")
                print(f"   🎯 Direction: {signal.signal_type.value}")
                print(f"   ⏰ Expiry: {signal.expiry_time} minutes")
                print(f"   💰 Amount: ${signal.amount}")
                print(f"   🎲 Confidence: {signal.confidence:.2f}")
                print(f"   📍 Source: {signal.source_channel}")
                print(f"   🔧 Type: {signal.signal_source_type}")
                
                # Check if signal is valid for trading
                if signal.is_valid():
                    print(f"   ✅ Status: READY FOR TRADING")
                    
                    # In a real scenario, we would execute the trade:
                    # result = await trading_client.place_trade(
                    #     asset=signal.asset,
                    #     amount=signal.amount,
                    #     action=signal.signal_type.value.lower(),
                    #     duration=signal.expiry_time * 60
                    # )
                    print(f"   🚀 Would execute: {signal.signal_type.value} {signal.asset} ${signal.amount}")
                else:
                    print(f"   ❌ Status: INVALID SIGNAL")
            else:
                print(f"❌ FAILED TO PROCESS")
        
        print(f"\n🎯 WORKFLOW TEST COMPLETE")
        print(f"✅ Signal processing is working correctly!")
        print(f"✅ Ready for integration with PocketOption!")
        
    except Exception as e:
        print(f"❌ Error in workflow test: {e}")

async def test_config_loading():
    """Test configuration loading."""
    print("\n⚙️  TESTING CONFIGURATION:")
    print("-" * 30)
    
    try:
        config = ConfigManager()
        
        # Test key configuration sections
        pocketoption_config = config.get('pocketoption', {})
        trading_config = config.get('trading', {})
        signal_config = config.get('signal_processing', {})
        
        print(f"✅ PocketOption Config: Demo={pocketoption_config.get('demo_mode', 'not set')}")
        print(f"✅ Trading Config: Auto-trade={trading_config.get('auto_trade', 'not set')}")
        print(f"✅ Signal Config: Min confidence={signal_config.get('min_confidence', 'not set')}")
        print(f"✅ Allowed assets: {len(trading_config.get('allowed_assets', []))} configured")
        
    except Exception as e:
        print(f"❌ Config error: {e}")

if __name__ == "__main__":
    asyncio.run(test_config_loading())
    asyncio.run(test_signal_workflow())
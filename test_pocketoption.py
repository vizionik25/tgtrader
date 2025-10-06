"""
Simple test script for PocketOption API integration.
This script will test the connection and basic functionality.
"""

import asyncio
import sys
sys.path.append('/home/vizionik/tgtrader')

from src.pocketoptionapi_async import AsyncPocketOptionClient, OrderDirection


async def test_pocketoption():
    """Test PocketOption API connection and basic functionality."""
    
    print("🚀 Testing PocketOption API Integration")
    print("=" * 50)
    
    # Get SSID from user
    ssid = input("Please enter your PocketOption SSID: ").strip()
    
    if not ssid:
        print("❌ SSID is required!")
        return
    
    # Create client
    client = AsyncPocketOptionClient(
        ssid=ssid,
        is_demo=True,  # Use demo mode for testing
        enable_logging=True
    )
    
    try:
        print("\n📡 Connecting to PocketOption...")
        await client.connect()
        print("✅ Connected successfully!")
        
        # Test balance
        print("\n💰 Getting account balance...")
        balance = await client.get_balance()
        print(f"Balance: {balance.balance} {balance.currency}")
        
        # Test placing a small demo trade
        print("\n📊 Testing trade placement (demo)...")
        order = await client.place_order(
            asset="EURUSD_otc",
            amount=1.0,
            direction=OrderDirection.CALL,
            duration=60
        )
        
        if order:
            print(f"✅ Demo trade placed successfully!")
            print(f"Order ID: {order.order_id}")
            print(f"Asset: {order.asset}")
            print(f"Amount: {order.amount}")
            print(f"Direction: {order.direction.value}")
            print(f"Duration: {order.duration}s")
        else:
            print("❌ Failed to place demo trade")
        
        # Test getting active orders
        print("\n📈 Getting active orders...")
        orders = await client.get_active_orders()
        print(f"Active orders: {len(orders)}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        
    finally:
        print("\n🔌 Disconnecting...")
        await client.disconnect()
        print("✅ Test completed!")


if __name__ == "__main__":
    asyncio.run(test_pocketoption())
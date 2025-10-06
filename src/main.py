"""
PocketOption trading bot using UNOFFICIAL API.

WARNING: Uses third-party reverse-engineered API (ChipaDevTeam).
PocketOption has NO official API. Use at your own risk.
"""

import asyncio
import signal
import sys
import logging

from src.config.config_manager import ConfigManager
from src.telegram_mcp import create_telegram_mcp_client
from src.signal_processor.signal_processor import SignalProcessor
from src.pocketoption.trading_client import PocketOptionClient
from src.utils.logger import setup_logging


class TradingBot:
    """Simple trading bot for PocketOption."""
    
    def __init__(self):
        """Initialize the trading bot."""
        self.config = ConfigManager()
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.telegram_client = None
        self.signal_processor = SignalProcessor(self.config)
        
        # Get PocketOption config safely
        pocketoption_config = self.config.get('pocketoption', {})
        if pocketoption_config is None:
            pocketoption_config = {}
        self.trading_client = PocketOptionClient(pocketoption_config)
        
        # Bot state
        self.running = False
        
    async def initialize(self) -> bool:
        """Initialize all components."""
        try:
            self.logger.info("🚀 Initializing PocketOption Trading Bot...")
            
            # Initialize telegram client if configured
            telegram_config = self.config.get('telegram_mcp', {})
            if telegram_config:
                self.telegram_client = create_telegram_mcp_client(telegram_config)
                if await self.telegram_client.start():
                    self.logger.info("✅ Telegram client connected")
                else:
                    self.logger.warning("⚠️ Telegram client failed to connect")
            
            # Initialize PocketOption client
            await self.trading_client.connect()
            
            self.logger.info("✅ Trading bot initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize trading bot: {e}")
            return False
    
    async def run(self):
        """Run the main trading bot loop."""
        self.running = True
        self.logger.info("🎯 Starting trading bot main loop...")
        
        # Setup graceful shutdown
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, shutting down...")
            self.running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            while self.running:
                try:
                    # Check for new signals
                    await self._check_for_signals()
                    
                    # Check account status
                    await self._check_account_status()
                    
                    # Wait before next iteration
                    await asyncio.sleep(10)
                    
                except Exception as e:
                    self.logger.error(f"Error in main loop: {e}")
                    await asyncio.sleep(30)
                    
        except KeyboardInterrupt:
            self.logger.info("Bot stopped by user")
        finally:
            await self._cleanup()
    
    async def _check_for_signals(self):
        """Check for new trading signals from Telegram."""
        if not self.telegram_client:
            return
            
        try:
            # Get recent signals from telegram
            signals = await self.telegram_client.get_recent_signals(
                signal_chats=[],  # Will use all available chats
                lookback_hours=1  # Check last hour
            )
            
            if not signals:
                return
            
            self.logger.info(f"📨 Found {len(signals)} potential signals")
            
            # Process each signal
            for telegram_message in signals:
                signal = self.signal_processor.process_signal({
                    'text': telegram_message.text,
                    'timestamp': telegram_message.timestamp.timestamp(),
                    'id': str(telegram_message.message_id)
                })
                
                if signal and signal.is_valid():
                    await self._execute_signal(signal)
                    
        except Exception as e:
            self.logger.error(f"Error checking for signals: {e}")
    
    async def _execute_signal(self, signal):
        """Execute a trading signal."""
        try:
            # Check if auto-trading is enabled
            trading_config = self.config.get('trading', {})
            auto_trade = trading_config.get('auto_trade', False) if trading_config else False
            
            if not auto_trade:
                self.logger.info(f"📊 Signal detected: {signal.signal_type.value} {signal.asset} "
                               f"${signal.amount} for {signal.expiry_time}min (auto-trade disabled)")
                return
            
            # Execute the trade
            self.logger.info(f"⚡ Executing trade: {signal.signal_type.value} {signal.asset}")
            
            trade_result = await self.trading_client.place_trade(
                asset=signal.asset,
                amount=signal.amount,
                action=signal.signal_type.value.lower(),  # "call" or "put"
                duration=signal.expiry_time * 60  # Convert minutes to seconds
            )
            
            if trade_result and trade_result.get('success'):
                self.logger.info(f"✅ Trade executed successfully! ID: {trade_result.get('trade_id')}")
            else:
                error = trade_result.get('error', 'Unknown error') if trade_result else 'No response'
                self.logger.error(f"❌ Trade execution failed: {error}")
                
        except Exception as e:
            self.logger.error(f"Error executing signal: {e}")
    
    async def _check_account_status(self):
        """Check account balance and status."""
        try:
            balance = await self.trading_client.get_balance()
            if balance is not None:
                self.logger.debug(f"💰 Current balance: ${balance:.2f}")
            
            # Check open positions
            positions = await self.trading_client.get_open_positions()
            if positions:
                self.logger.debug(f"📈 Open positions: {len(positions)}")
                
        except Exception as e:
            self.logger.debug(f"Error checking account status: {e}")
    
    async def _cleanup(self):
        """Cleanup resources."""
        self.logger.info("🧹 Cleaning up resources...")
        
        if self.telegram_client:
            await self.telegram_client.stop()
        
        if self.trading_client:
            await self.trading_client.disconnect()
        
        self.logger.info("✅ Cleanup completed")


async def main():
    """Main entry point."""
    try:
        # Setup logging
        config = ConfigManager()
        setup_logging(config)
        
        # Create and initialize bot
        bot = TradingBot()
        
        if not await bot.initialize():
            print("❌ Failed to initialize trading bot")
            sys.exit(1)
        
        # Run the bot
        await bot.run()
        
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
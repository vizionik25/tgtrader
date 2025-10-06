"""
PocketOption Trading Bot
Main entry point for the trading bot application.
"""

import asyncio
import logging
import signal
import sys
from pathlib import Path

from src.config.config_manager import ConfigManager
from src.mcp_client.mcp_client import MCPClient
from src.signal_processor.signal_processor import SignalProcessor
from src.pocketoption.trading_client import TradingClient
from src.risk_manager.risk_manager import RiskManager
from src.ai_model.gemini_analyzer import GeminiAIAnalyzer
from src.utils.logger import setup_logging


class TradingBot:
    """Main trading bot class that orchestrates all components."""
    
    def __init__(self):
        self.config = ConfigManager()
        self.logger = setup_logging(self.config)
        self.mcp_client = MCPClient(self.config)
        self.signal_processor = SignalProcessor(self.config)
        self.trading_client = TradingClient(self.config)
        self.risk_manager = RiskManager(self.config)
        self.ai_analyzer = GeminiAIAnalyzer(self.config)
        self.running = False
        
    async def start(self):
        """Start the trading bot."""
        self.logger.info("Starting PocketOption Trading Bot...")
        
        try:
            # Initialize components
            await self._initialize_ai_model()
            await self.mcp_client.connect()
            await self.trading_client.connect()
            
            self.running = True
            self.logger.info("Trading bot started successfully")
            
            # Main loop
            await self.run_main_loop()
            
        except Exception as e:
            self.logger.error(f"Error starting trading bot: {e}")
            await self.stop()
            
    async def stop(self):
        """Stop the trading bot."""
        self.logger.info("Stopping trading bot...")
        self.running = False
        
        # Cleanup connections
        if hasattr(self, 'mcp_client'):
            await self.mcp_client.disconnect()
        if hasattr(self, 'trading_client'):
            await self.trading_client.disconnect()
            
        self.logger.info("Trading bot stopped")
        
    async def _initialize_ai_model(self):
        """Initialize the AI model with API key."""
        try:
            # Get API key from configuration
            api_key = self.config.ai.get('api_key')
            
            if not api_key:
                raise ValueError(
                    "Gemini API key not configured. Please set GEMINI_API_KEY environment variable "
                    "or add it to your config.yaml file."
                )
                
            await self.ai_analyzer.initialize(api_key)
            self.logger.info("AI model initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize AI model: {e}")
            raise
        
    async def run_main_loop(self):
        """Main processing loop."""
        while self.running:
            try:
                # Get new signals from MCP server
                signals = await self.mcp_client.get_signals()
                
                for signal_data in signals:
                    # Process the signal
                    processed_signal = self.signal_processor.process_signal(signal_data)
                    
                    if processed_signal and processed_signal.is_valid():
                        # AI Analysis - let AI decide on the trade
                        ai_analysis = await self.ai_analyzer.analyze_signal(
                            signal_data=signal_data.__dict__ if hasattr(signal_data, '__dict__') else signal_data
                        )
                        
                        self.logger.info(f"AI Analysis: {ai_analysis.decision.value} (confidence: {ai_analysis.confidence:.2f})")
                        self.logger.info(f"AI Reasoning: {ai_analysis.reasoning}")
                        
                        # Check if AI recommends executing the trade
                        if await self.ai_analyzer.should_execute_trade(ai_analysis):
                            # Check risk management
                            if self.risk_manager.can_trade(processed_signal):
                                # Use AI suggested amounts if available
                                if ai_analysis.suggested_amount:
                                    processed_signal.amount = ai_analysis.suggested_amount
                                if ai_analysis.suggested_expiry:
                                    processed_signal.expiry_time = ai_analysis.suggested_expiry
                                
                                # Execute trade
                                trade_result = await self.trading_client.execute_trade(processed_signal)
                                
                                if trade_result:
                                    self.risk_manager.update_positions(trade_result)
                                    self.logger.info(f"Trade executed: {trade_result}")
                                    
                                    # Log AI contribution
                                    self.logger.info(f"Trade executed based on AI recommendation (confidence: {ai_analysis.confidence:.2f})")
                                else:
                                    self.logger.warning("Trade execution failed")
                            else:
                                self.logger.warning("Trade rejected by risk manager despite AI approval")
                        else:
                            self.logger.info(f"Trade rejected by AI: {ai_analysis.reasoning}")
                
                # Sleep before next iteration
                await asyncio.sleep(1)
                
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}")
                await asyncio.sleep(5)  # Wait before retrying


async def main():
    """Main function."""
    bot = TradingBot()
    
    # Setup signal handlers for graceful shutdown
    def signal_handler(signum, frame):
        asyncio.create_task(bot.stop())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        await bot.start()
    except KeyboardInterrupt:
        await bot.stop()
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        await bot.stop()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
"""
PocketOption trading client for executing trades using the real PocketOptionAPI.
"""

import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass

from src.config.config_manager import ConfigManager
from src.signal_processor.signal_processor import TradingSignal, SignalType
from src.pocketoptionapi_async import AsyncPocketOptionClient, OrderDirection


@dataclass
class TradeResult:
    """Represents the result of a trade execution."""
    trade_id: str
    signal_id: str
    asset: str
    direction: str
    amount: float
    expiry_time: int
    timestamp: datetime
    success: bool
    message: str


class PocketOptionClient:
    """PocketOption trading client using ChipaDevTeam's community API.
    
    This uses the best available unofficial API for PocketOption automation.
    Thoroughly tested and widely used in the trading community.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize PocketOption client."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.client: Optional[AsyncPocketOptionClient] = None
        self.connected = False
        
        # Get configuration
        self.ssid = config.get('ssid', '')
        self.demo_mode = config.get('demo_mode', True)
        self.enable_logging = config.get('enable_logging', False)
        
    async def connect(self):
        """Connect to PocketOption using the real API."""
        self.logger.info("Connecting to PocketOption...")
        
        if not self.ssid:
            raise ValueError("SSID is required for PocketOption connection. Please configure pocketoption.ssid in config.yaml")
        
        try:
            # Initialize the real PocketOption client
            self.client = AsyncPocketOptionClient(
                ssid=self.ssid,
                is_demo=self.demo_mode,
                enable_logging=self.enable_logging
            )
            
            # Connect to PocketOption
            await self.client.connect()
            self.connected = True
            
            # Get balance to verify connection
            balance = await self.client.get_balance()
            self.logger.info(f"✅ Connected to PocketOption successfully! Balance: {balance.balance} {balance.currency}")
            
        except Exception as e:
            self.logger.error(f"Failed to connect to PocketOption: {e}")
            self.connected = False
            raise
            
    async def disconnect(self):
        """Disconnect from PocketOption."""
        if self.client:
            await self.client.disconnect()
            self.connected = False
            self.logger.info("Disconnected from PocketOption")
            
    async def place_trade(self, asset: str, amount: float, action: str, duration: int = 60) -> Optional[Dict[str, Any]]:
        """Place a trade on PocketOption."""
        if not self.connected or not self.client:
            self.logger.error("Not connected to PocketOption")
            return None
            
        try:
            self.logger.info(f"Placing trade: {action.upper()} {asset} ${amount} for {duration}s")
            
            # Convert action to OrderDirection
            if action.lower() == "call":
                direction = OrderDirection.CALL
            elif action.lower() == "put":
                direction = OrderDirection.PUT
            else:
                raise ValueError(f"Invalid action: {action}. Must be 'call' or 'put'")
            
            # Place the order using the real API
            order = await self.client.place_order(
                asset=asset,
                amount=amount,
                direction=direction,
                duration=duration
            )
            
            if order and order.order_id:
                self.logger.info(f"✅ Trade placed successfully! Order ID: {order.order_id}")
                return {
                    'success': True,
                    'trade_id': order.order_id,
                    'asset': asset,
                    'amount': amount,
                    'direction': direction.value,
                    'duration': duration
                }
            else:
                self.logger.error("Trade placement failed - no order returned")
                return {'success': False, 'error': 'No order returned from API'}
                
        except Exception as e:
            self.logger.error(f"Error placing trade: {e}")
            return {'success': False, 'error': str(e)}
    
    async def get_balance(self) -> Optional[float]:
        """Get current account balance."""
        if not self.connected or not self.client:
            self.logger.warning("Not connected to PocketOption")
            return None
            
        try:
            balance = await self.client.get_balance()
            return balance.balance
        except Exception as e:
            self.logger.error(f"Error getting balance: {e}")
            return None
            
    async def get_open_positions(self) -> list:
        """Get list of open trading positions."""
        if not self.connected or not self.client:
            return []
            
        try:
            # Get active orders using the real API
            orders = await self.client.get_active_orders()
            return orders if orders else []
        except Exception as e:
            self.logger.error(f"Error getting open positions: {e}")
            return []
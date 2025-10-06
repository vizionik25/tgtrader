"""
Telegram MCP Client - Integration with telegram-mcp server
Handles communication with the telegram-mcp server for signal retrieval.
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
import aiohttp
from dataclasses import dataclass

logger = logging.getLogger(__name__)

logger = logging.getLogger(__name__)


@dataclass
class TelegramMessage:
    """Represents a message from Telegram."""
    message_id: int
    chat_id: int
    sender_name: str
    text: str
    timestamp: datetime
    raw_data: Dict[str, Any]


@dataclass
class TelegramChat:
    """Represents a Telegram chat."""
    chat_id: int
    title: str
    chat_type: str
    username: Optional[str] = None
    unread_count: int = 0


class TelegramMCPClient:
    """
    Client for communicating with telegram-mcp server.
    Provides high-level interface for retrieving trading signals from Telegram.
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.base_url = config.get('url', 'http://localhost:8001')
        self.timeout = config.get('timeout', 30)
        self.retry_attempts = config.get('retry_attempts', 3)
        self.retry_delay = config.get('retry_delay', 5)
        self.session: Optional[aiohttp.ClientSession] = None
        self._request_id = 0
        
    async def start(self) -> bool:
        """Initialize the client and establish connection."""
        try:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            )
            
            # Test connection
            health_check = await self.health_check()
            if health_check:
                logger.info("Successfully connected to telegram-mcp server")
                return True
            else:
                logger.error("Failed to connect to telegram-mcp server")
                return False
                
        except Exception as e:
            logger.error(f"Failed to start telegram-mcp client: {e}")
            return False
    
    async def stop(self):
        """Clean up and close connections."""
        if self.session:
            await self.session.close()
            self.session = None
    
    def _get_request_id(self) -> int:
        """Generate unique request ID."""
        self._request_id += 1
        return self._request_id
    
    async def _make_request(self, method: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """Make JSON-RPC request to telegram-mcp server."""
        if not self.session:
            logger.error("Client not started")
            return None
        
        request_data = {
            "jsonrpc": "2.0",
            "id": self._get_request_id(),
            "method": method,
            "params": params or {}
        }
        
        for attempt in range(self.retry_attempts):
            try:
                async with self.session.post(
                    f"{self.base_url}/mcp",
                    json=request_data,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        if "error" in result:
                            logger.error(f"MCP error: {result['error']}")
                            return None
                        return result.get("result")
                    else:
                        logger.error(f"HTTP error {response.status}: {await response.text()}")
                        
            except Exception as e:
                logger.warning(f"Request attempt {attempt + 1} failed: {e}")
                if attempt < self.retry_attempts - 1:
                    await asyncio.sleep(self.retry_delay)
                else:
                    logger.error(f"All {self.retry_attempts} attempts failed for {method}")
        
        return None
    
    async def health_check(self) -> bool:
        """Check if telegram-mcp server is healthy."""
        try:
            # Try to get user info as health check
            result = await self._make_request("get_me")
            return result is not None
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
    
    async def get_chats(self, chat_type: Optional[str] = None, limit: int = 20) -> List[TelegramChat]:
        """Get list of chats."""
        try:
            params: Dict[str, Union[str, int]] = {"limit": limit}
            if chat_type:
                params["chat_type"] = chat_type
            
            result = await self._make_request("list_chats", params)
            if not result:
                return []
            
            chats = []
            # Parse the result string and extract chat information
            lines = result.split('\n') if isinstance(result, str) else []
            
            for line in lines:
                if line.strip() and "Chat ID:" in line:
                    try:
                        # Parse: "Chat ID: 123456789, Title: Example Chat, Type: group"
                        parts = line.split(',')
                        chat_id = int(parts[0].split(':')[1].strip())
                        title = parts[1].split(':')[1].strip() if len(parts) > 1 else "Unknown"
                        chat_type = parts[2].split(':')[1].strip() if len(parts) > 2 else "unknown"
                        
                        # Extract username if present
                        username = None
                        unread_count = 0
                        for part in parts[3:]:
                            if "Username:" in part:
                                username = part.split(':')[1].strip().replace('@', '')
                            elif "Unread:" in part:
                                unread_count = int(part.split(':')[1].strip())
                        
                        chats.append(TelegramChat(
                            chat_id=chat_id,
                            title=title,
                            chat_type=chat_type,
                            username=username,
                            unread_count=unread_count
                        ))
                    except (ValueError, IndexError) as e:
                        logger.warning(f"Failed to parse chat line: {line} - {e}")
            
            return chats
            
        except Exception as e:
            logger.error(f"Failed to get chats: {e}")
            return []
    
    async def get_messages(
        self,
        chat_id: int,
        limit: int = 20,
        search_query: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> List[TelegramMessage]:
        """Get messages from a specific chat."""
        try:
            params: Dict[str, Union[str, int]] = {
                "chat_id": chat_id,
                "limit": limit
            }
            
            if search_query:
                params["search_query"] = search_query
            if from_date:
                params["from_date"] = from_date.strftime("%Y-%m-%d")
            if to_date:
                params["to_date"] = to_date.strftime("%Y-%m-%d")
            
            result = await self._make_request("list_messages", params)
            if not result:
                return []
            
            messages = []
            lines = result.split('\n') if isinstance(result, str) else []
            
            for line in lines:
                if line.strip() and "ID:" in line:
                    try:
                        # Parse: "ID: 123 | Sender Name | Date: 2024-01-01 12:00:00 | Message: text"
                        parts = line.split(' | ')
                        if len(parts) >= 4:
                            message_id = int(parts[0].split(':')[1].strip())
                            sender_name = parts[1].strip()
                            date_str = parts[2].split(':', 1)[1].strip()
                            message_text = parts[3].split(':', 1)[1].strip()
                            
                            # Parse timestamp
                            try:
                                timestamp = datetime.fromisoformat(date_str)
                            except:
                                timestamp = datetime.now()
                            
                            messages.append(TelegramMessage(
                                message_id=message_id,
                                chat_id=chat_id,
                                sender_name=sender_name,
                                text=message_text,
                                timestamp=timestamp,
                                raw_data={"line": line}
                            ))
                    except (ValueError, IndexError) as e:
                        logger.warning(f"Failed to parse message line: {line} - {e}")
            
            return messages
            
        except Exception as e:
            logger.error(f"Failed to get messages from chat {chat_id}: {e}")
            return []
    
    async def get_recent_signals(
        self,
        signal_chats: List[int],
        lookback_hours: int = 24,
        signal_keywords: Optional[List[str]] = None
    ) -> List[TelegramMessage]:
        """
        Get recent trading signals from specified chats.
        
        Args:
            signal_chats: List of chat IDs to monitor for signals
            lookback_hours: How many hours back to look for signals
            signal_keywords: Keywords to filter signals (optional)
        """
        try:
            from_date = datetime.now() - timedelta(hours=lookback_hours)
            all_signals = []
            
            for chat_id in signal_chats:
                try:
                    messages = await self.get_messages(
                        chat_id=chat_id,
                        limit=50,  # Get more messages to increase signal chances
                        from_date=from_date
                    )
                    
                    # Filter for potential trading signals
                    for message in messages:
                        if self._is_potential_signal(message, signal_keywords):
                            all_signals.append(message)
                            
                except Exception as e:
                    logger.warning(f"Failed to get signals from chat {chat_id}: {e}")
            
            # Sort by timestamp, newest first
            all_signals.sort(key=lambda x: x.timestamp, reverse=True)
            
            logger.info(f"Retrieved {len(all_signals)} potential signals from {len(signal_chats)} chats")
            return all_signals
            
        except Exception as e:
            logger.error(f"Failed to get recent signals: {e}")
            return []
    
    def _is_potential_signal(self, message: TelegramMessage, keywords: Optional[List[str]] = None) -> bool:
        """Check if a message could be a trading signal."""
        text = message.text.lower()
        
        # Default trading signal keywords
        signal_indicators = [
            'buy', 'sell', 'call', 'put', 'trade', 'signal',
            'usd', 'eur', 'gbp', 'jpy', 'btc', 'eth',
            'gold', 'oil', 'nasdaq', 'sp500', 'forex'
        ]
        
        # Add custom keywords if provided
        if keywords:
            signal_indicators.extend([k.lower() for k in keywords])
        
        # Check if message contains any signal indicators
        has_indicator = any(indicator in text for indicator in signal_indicators)
        
        # Check for price/percentage patterns
        has_price_pattern = any(pattern in text for pattern in ['$', '%', 'pips', 'points'])
        
        # Filter out very short messages (likely not signals)
        is_substantial = len(text.strip()) > 10
        
        return has_indicator and (has_price_pattern or is_substantial)
    
    async def send_message(self, chat_id: int, message: str) -> bool:
        """Send a message to a specific chat."""
        try:
            result = await self._make_request("send_message", {
                "chat_id": chat_id,
                "message": message
            })
            return result is not None and "successfully" in str(result).lower()
            
        except Exception as e:
            logger.error(f"Failed to send message to chat {chat_id}: {e}")
            return False
    
    async def join_chat_by_link(self, invite_link: str) -> bool:
        """Join a chat using invite link."""
        try:
            result = await self._make_request("join_chat_by_link", {
                "link": invite_link
            })
            return result is not None and "successfully" in str(result).lower()
            
        except Exception as e:
            logger.error(f"Failed to join chat via link {invite_link}: {e}")
            return False
    
    async def search_public_chats(self, query: str) -> List[Dict[str, Any]]:
        """Search for public chats/channels."""
        try:
            result = await self._make_request("search_public_chats", {
                "query": query
            })
            
            if result:
                try:
                    parsed = json.loads(result) if isinstance(result, str) else result
                    return parsed if isinstance(parsed, list) else []
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse search results: {result}")
            
            return []
            
        except Exception as e:
            logger.error(f"Failed to search public chats: {e}")
            return []


# Factory function for easy instantiation
def create_telegram_mcp_client(config: Dict[str, Any]) -> TelegramMCPClient:
    """Create and return a TelegramMCPClient instance."""
    return TelegramMCPClient(config)
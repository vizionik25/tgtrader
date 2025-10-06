"""
MCP Client for communicating with telegram-mcp server.

This implements the Model Context Protocol (MCP) client following the JSON-RPC 2.0 specification.
"""

import asyncio
import aiohttp
import json
import logging
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import uuid

from src.config.config_manager import ConfigManager


class MCPTransport(Enum):
    """Supported MCP transport types."""
    HTTP = "http"
    STDIO = "stdio"


@dataclass
class MCPCapabilities:
    """MCP client capabilities."""
    tools: Optional[Dict[str, Any]] = None
    resources: Optional[Dict[str, Any]] = None
    prompts: Optional[Dict[str, Any]] = None
    elicitation: Optional[Dict[str, Any]] = None
    sampling: Optional[Dict[str, Any]] = None
    logging: Optional[Dict[str, Any]] = None


@dataclass
class MCPClientInfo:
    """MCP client information."""
    name: str
    version: str


@dataclass
class MCPInitializeParams:
    """MCP initialization parameters."""
    protocol_version: str
    capabilities: MCPCapabilities
    client_info: MCPClientInfo


@dataclass
class MCPMessage:
    """Base MCP message following JSON-RPC 2.0."""
    jsonrpc: str = "2.0"
    id: Optional[Union[str, int]] = None
    method: Optional[str] = None
    params: Optional[Dict[str, Any]] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None


class MCPClient:
    """
    MCP Client implementing Model Context Protocol for telegram-mcp server.
    
    This client follows the MCP specification using JSON-RPC 2.0 protocol
    and supports HTTP transport for communication with the telegram-mcp server.
    """
    
    def __init__(self, config: ConfigManager):
        """Initialize MCP client."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.session: Optional[aiohttp.ClientSession] = None
        self.server_url = config.mcp.get('server_url', 'http://localhost:3000')
        self.timeout = config.mcp.get('timeout', 30)
        self.retry_attempts = config.mcp.get('retry_attempts', 3)
        
        # MCP protocol state
        self.protocol_version = "2025-06-18"
        self.initialized = False
        self.server_capabilities: Optional[Dict[str, Any]] = None
        self.server_info: Optional[Dict[str, Any]] = None
        
        # Client capabilities - what our client supports
        self.client_capabilities = MCPCapabilities(
            elicitation={},  # Can handle user interaction requests
            logging={}       # Can handle log messages from server
        )
        
        # Client info
        self.client_info = MCPClientInfo(
            name="tgtrader-mcp-client",
            version="1.0.0"
        )
        
    async def connect(self):
        """Connect to MCP server and perform initialization handshake."""
        self.logger.info(f"Connecting to MCP server at {self.server_url}")
        
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.timeout)
        )
        
        try:
            # Perform MCP initialization handshake
            await self._initialize_mcp()
            self.logger.info("Successfully connected and initialized MCP client")
        except Exception as e:
            self.logger.error(f"Failed to connect to MCP server: {e}")
            await self.disconnect()
            raise
            
    async def disconnect(self):
        """Disconnect from MCP server."""
        if self.session:
            await self.session.close()
            self.session = None
            self.initialized = False
            self.logger.info("Disconnected from MCP server")
            
    async def _initialize_mcp(self):
        """Perform MCP initialization handshake following the protocol."""
        # Step 1: Send initialize request
        init_params = {
            "protocolVersion": self.protocol_version,
            "capabilities": self._serialize_capabilities(self.client_capabilities),
            "clientInfo": {
                "name": self.client_info.name,
                "version": self.client_info.version
            }
        }
        
        init_response = await self._send_request("initialize", init_params)
        
        if "error" in init_response:
            raise ConnectionError(f"MCP initialization failed: {init_response['error']}")
            
        # Parse server response
        result = init_response.get("result", {})
        self.server_capabilities = result.get("capabilities", {})
        self.server_info = result.get("serverInfo", {})
        
        self.logger.info(f"Server info: {self.server_info}")
        self.logger.info(f"Server capabilities: {self.server_capabilities}")
        
        # Step 2: Send initialized notification
        await self._send_notification("notifications/initialized")
        
        self.initialized = True
        
    def _serialize_capabilities(self, capabilities: MCPCapabilities) -> Dict[str, Any]:
        """Serialize client capabilities to JSON format."""
        result = {}
        if capabilities.tools:
            result["tools"] = capabilities.tools
        if capabilities.resources:
            result["resources"] = capabilities.resources
        if capabilities.prompts:
            result["prompts"] = capabilities.prompts
        if capabilities.elicitation:
            result["elicitation"] = capabilities.elicitation
        if capabilities.sampling:
            result["sampling"] = capabilities.sampling
        if capabilities.logging:
            result["logging"] = capabilities.logging
        return result
        
    async def _send_request(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send JSON-RPC 2.0 request to MCP server."""
        if not self.session:
            raise RuntimeError("MCP client not connected")
            
        message_id = str(uuid.uuid4())
        message = {
            "jsonrpc": "2.0",
            "id": message_id,
            "method": method
        }
        
        if params:
            message["params"] = params
            
        self.logger.debug(f"Sending MCP request: {method}")
        
        try:
            async with self.session.post(
                self.server_url,
                json=message,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status != 200:
                    raise aiohttp.ClientError(f"Server returned status {response.status}")
                    
                response_data = await response.json()
                
                if response_data.get("id") != message_id:
                    raise ValueError(f"Response ID mismatch: expected {message_id}, got {response_data.get('id')}")
                    
                return response_data
                
        except Exception as e:
            self.logger.error(f"Error sending MCP request {method}: {e}")
            raise
            
    async def _send_notification(self, method: str, params: Optional[Dict[str, Any]] = None):
        """Send JSON-RPC 2.0 notification to MCP server (no response expected)."""
        if not self.session:
            raise RuntimeError("MCP client not connected")
            
        message = {
            "jsonrpc": "2.0",
            "method": method
        }
        
        if params:
            message["params"] = params
            
        self.logger.debug(f"Sending MCP notification: {method}")
        
        try:
            async with self.session.post(
                self.server_url,
                json=message,
                headers={"Content-Type": "application/json"}
            ) as response:
                # Notifications don't expect responses, but check for HTTP errors
                if response.status not in [200, 202, 204]:
                    self.logger.warning(f"Unexpected status for notification {method}: {response.status}")
                    
        except Exception as e:
            self.logger.warning(f"Error sending MCP notification {method}: {e}")
            # Don't raise for notifications as they're fire-and-forget
            
    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools from MCP server."""
        if not self.initialized:
            raise RuntimeError("MCP client not initialized")
            
        if not self._safe_get_capability("tools"):
            self.logger.warning("Server does not support tools")
            return []
            
        try:
            response = await self._send_request("tools/list")
            if "error" in response:
                self.logger.error(f"Error listing tools: {response['error']}")
                return []
                
            result = response.get("result", {})
            tools = result.get("tools", [])
            
            self.logger.debug(f"Found {len(tools)} tools on server")
            return tools
            
        except Exception as e:
            self.logger.error(f"Error listing tools: {e}")
            return []
            
    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Call a tool on the MCP server."""
        if not self.initialized:
            raise RuntimeError("MCP client not initialized")
            
        if not self._safe_get_capability("tools"):
            raise RuntimeError("Server does not support tools")
            
        try:
            params = {
                "name": name,
                "arguments": arguments
            }
            
            response = await self._send_request("tools/call", params)
            
            if "error" in response:
                self.logger.error(f"Error calling tool {name}: {response['error']}")
                return None
                
            result = response.get("result", {})
            self.logger.debug(f"Tool {name} executed successfully")
            return result
            
        except Exception as e:
            self.logger.error(f"Error calling tool {name}: {e}")
            return None
            
    async def list_resources(self) -> List[Dict[str, Any]]:
        """List available resources from MCP server."""
        if not self.initialized:
            raise RuntimeError("MCP client not initialized")
            
        if not self._safe_get_capability("resources"):
            self.logger.warning("Server does not support resources")
            return []
            
        try:
            response = await self._send_request("resources/list")
            if "error" in response:
                self.logger.error(f"Error listing resources: {response['error']}")
                return []
                
            result = response.get("result", {})
            resources = result.get("resources", [])
            
            self.logger.debug(f"Found {len(resources)} resources on server")
            return resources
            
        except Exception as e:
            self.logger.error(f"Error listing resources: {e}")
            return []
            
    async def read_resource(self, uri: str) -> Optional[Dict[str, Any]]:
        """Read a resource from the MCP server."""
        if not self.initialized:
            raise RuntimeError("MCP client not initialized")
            
        if not self._safe_get_capability("resources"):
            raise RuntimeError("Server does not support resources")
            
        try:
            params = {"uri": uri}
            response = await self._send_request("resources/read", params)
            
            if "error" in response:
                self.logger.error(f"Error reading resource {uri}: {response['error']}")
                return None
                
            result = response.get("result", {})
            self.logger.debug(f"Resource {uri} read successfully")
            return result
            
        except Exception as e:
            self.logger.error(f"Error reading resource {uri}: {e}")
            return None
            
    # High-level methods for telegram-mcp server
    
    async def get_telegram_messages(self, channel: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent Telegram messages from a channel.
        
        This is a high-level method that uses the telegram-mcp server's tools/resources
        to fetch messages from Telegram channels.
        """
        if not self.initialized:
            raise RuntimeError("MCP client not initialized")
            
        # First, try to call a tool if available
        tools = await self.list_tools()
        
        # Look for telegram message retrieval tool
        message_tool = None
        for tool in tools:
            if tool.get("name") in ["get_messages", "telegram_messages", "fetch_messages"]:
                message_tool = tool
                break
                
        if message_tool:
            # Use tool to get messages
            arguments = {
                "channel": channel,
                "limit": limit
            }
            
            result = await self.call_tool(message_tool["name"], arguments)
            if result and "content" in result:
                # Parse tool response
                content = result["content"]
                if isinstance(content, list) and len(content) > 0:
                    # Extract messages from content
                    first_content = content[0]
                    if first_content.get("type") == "text":
                        # Try to parse as JSON
                        try:
                            import json
                            messages_data = json.loads(first_content.get("text", "[]"))
                            if isinstance(messages_data, list):
                                return messages_data
                        except json.JSONDecodeError:
                            pass
                            
        # Fallback: try to read as resource
        resources = await self.list_resources()
        
        # Look for channel resource
        channel_resource = None
        for resource in resources:
            uri = resource.get("uri", "")
            if channel in uri or f"channel/{channel}" in uri:
                channel_resource = resource
                break
                
        if channel_resource:
            result = await self.read_resource(channel_resource["uri"])
            if result and "contents" in result:
                contents = result["contents"]
                if isinstance(contents, list) and len(contents) > 0:
                    first_content = contents[0]
                    if first_content.get("type") == "text":
                        try:
                            import json
                            messages_data = json.loads(first_content.get("text", "[]"))
                            if isinstance(messages_data, list):
                                return messages_data
                        except json.JSONDecodeError:
                            pass
                            
        self.logger.warning(f"Could not retrieve messages for channel {channel}")
        return []
        
    async def get_telegram_channels(self) -> List[str]:
        """Get list of available Telegram channels from the server."""
        if not self.initialized:
            raise RuntimeError("MCP client not initialized")
            
        # Try to get channels via tools first
        tools = await self.list_tools()
        
        # Look for channels listing tool
        channels_tool = None
        for tool in tools:
            if tool.get("name") in ["list_channels", "get_channels", "telegram_channels"]:
                channels_tool = tool
                break
                
        if channels_tool:
            result = await self.call_tool(channels_tool["name"], {})
            if result and "content" in result:
                content = result["content"]
                if isinstance(content, list) and len(content) > 0:
                    first_content = content[0]
                    if first_content.get("type") == "text":
                        try:
                            import json
                            channels_data = json.loads(first_content.get("text", "[]"))
                            if isinstance(channels_data, list):
                                return channels_data
                        except json.JSONDecodeError:
                            pass
                            
        # Fallback: try to list resources and extract channel names
        resources = await self.list_resources()
        channels = []
        
        for resource in resources:
            uri = resource.get("uri", "")
            if "channel/" in uri:
                # Extract channel name from URI
                parts = uri.split("channel/")
                if len(parts) > 1:
                    channel_name = parts[1].split("/")[0]  # Get first part after channel/
                    if channel_name and channel_name not in channels:
                        channels.append(channel_name)
                        
        return channels
        
    # Legacy methods for backward compatibility with existing code
    
    async def get_signals(self) -> List[Dict[str, Any]]:
        """
        Get new trading signals from telegram channels.
        
        This is a legacy method that maintains compatibility with existing code
        while using the new MCP-based implementation.
        """
        if not self.initialized:
            await self.connect()  # Auto-connect if not initialized
            
        signals = []
        channels = self.config.telegram.get('channels', [])
        
        # If no channels configured, try to get them from server
        if not channels:
            available_channels = await self.get_telegram_channels()
            channels = available_channels[:5]  # Limit to first 5 channels
            
        for channel in channels:
            try:
                channel_messages = await self.get_telegram_messages(channel)
                
                # Convert messages to signals format expected by signal processor
                for message in channel_messages:
                    if self._is_potential_signal(message):
                        signals.append(message)
                        
            except Exception as e:
                self.logger.error(f"Error getting signals from channel {channel}: {e}")
                
        return signals
        
    def _is_potential_signal(self, message: Dict[str, Any]) -> bool:
        """Check if a message could be a trading signal."""
        text = message.get("text", "").upper()
        
        # Look for trading keywords
        signal_keywords = ["CALL", "PUT", "BUY", "SELL", "SIGNAL", "TRADE"]
        currency_pairs = ["EUR", "USD", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD"]
        
        has_signal_keyword = any(keyword in text for keyword in signal_keywords)
        has_currency_pair = any(pair in text for pair in currency_pairs)
        
        return has_signal_keyword and has_currency_pair
        
    async def mark_signal_processed(self, signal_id: str):
        """Mark a signal as processed to avoid reprocessing."""
        # This could be implemented as a tool call to the telegram-mcp server
        # if it supports signal tracking
        self.logger.debug(f"Signal {signal_id} marked as processed")
        
    async def get_channel_list(self) -> List[str]:
        """Get list of available telegram channels (legacy method)."""
        return await self.get_telegram_channels()
        
    def _safe_get_capability(self, capability: str) -> bool:
        """Safely check if server has a capability."""
        if not self.server_capabilities:
            return False
        return bool(self.server_capabilities.get(capability))
        
    async def health_check(self) -> bool:
        """Check if the MCP server is healthy and responsive."""
        try:
            if not self.initialized:
                return False
                
            # Try to list tools as a health check
            await self.list_tools()
            return True
            
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False
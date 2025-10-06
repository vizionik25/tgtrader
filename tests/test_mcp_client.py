"""
Test suite for the MCP client module.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from src.mcp_client.mcp_client import MCPClient, MCPCapabilities, MCPClientInfo
from src.config.config_manager import ConfigManager


class TestMCPClient:
    """Test cases for MCPClient class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        # Create a mock config
        self.config = Mock(spec=ConfigManager)
        self.config.mcp = {
            'server_url': 'http://localhost:3000',
            'timeout': 30,
            'retry_attempts': 3
        }
        self.config.telegram = {
            'channels': ['test_channel_1', 'test_channel_2']
        }
        
        self.client = MCPClient(self.config)
        
    def test_initialization(self):
        """Test MCP client initialization."""
        assert self.client.server_url == 'http://localhost:3000'
        assert self.client.timeout == 30
        assert self.client.protocol_version == "2025-06-18"
        assert not self.client.initialized
        assert self.client.client_info.name == "tgtrader-mcp-client"
        
    def test_serialize_capabilities(self):
        """Test capability serialization."""
        capabilities = MCPCapabilities(
            tools={"listChanged": True},
            elicitation={}
        )
        
        serialized = self.client._serialize_capabilities(capabilities)
        
        assert "tools" in serialized
        assert "elicitation" in serialized
        assert "resources" not in serialized  # Should not include None values
        assert serialized["tools"]["listChanged"] is True
        
    @pytest.mark.asyncio
    async def test_send_request_structure(self):
        """Test JSON-RPC request structure."""
        # Mock the HTTP session
        mock_response = Mock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "jsonrpc": "2.0",
            "id": "test-id",
            "result": {"test": "data"}
        })
        
        mock_session = Mock()
        mock_session.post = AsyncMock()
        mock_session.post.return_value.__aenter__ = AsyncMock(return_value=mock_response)
        mock_session.post.return_value.__aexit__ = AsyncMock(return_value=None)
        
        self.client.session = mock_session
        
        # Mock uuid to return predictable ID
        with patch('uuid.uuid4', return_value=Mock(hex="test-id")):
            with patch.object(mock_response.json.return_value, 'get', return_value="test-id"):
                mock_response.json.return_value = {
                    "jsonrpc": "2.0", 
                    "id": "test-id", 
                    "result": {"test": "data"}
                }
                
                result = await self.client._send_request("test/method", {"param": "value"})
                
                # Verify request structure
                call_args = mock_session.post.call_args
                sent_data = call_args[1]['json']
                
                assert sent_data["jsonrpc"] == "2.0"
                assert sent_data["method"] == "test/method"
                assert sent_data["params"] == {"param": "value"}
                assert "id" in sent_data
                
    @pytest.mark.asyncio 
    async def test_initialization_flow(self):
        """Test MCP initialization handshake."""
        # Mock successful initialization response
        init_response = {
            "jsonrpc": "2.0",
            "id": "init-id",
            "result": {
                "protocolVersion": "2025-06-18",
                "capabilities": {
                    "tools": {"listChanged": True},
                    "resources": {}
                },
                "serverInfo": {
                    "name": "telegram-mcp",
                    "version": "1.0.0"
                }
            }
        }
        
        # Mock the HTTP session and responses
        mock_session = Mock()
        self.client.session = mock_session
        
        with patch.object(self.client, '_send_request', new_callable=AsyncMock) as mock_send_request:
            with patch.object(self.client, '_send_notification', new_callable=AsyncMock) as mock_send_notification:
                mock_send_request.return_value = init_response
                
                await self.client._initialize_mcp()
                
                # Verify initialization request was sent
                mock_send_request.assert_called_once()
                call_args = mock_send_request.call_args
                assert call_args[0][0] == "initialize"
                
                init_params = call_args[0][1]
                assert init_params["protocolVersion"] == "2025-06-18"
                assert "capabilities" in init_params
                assert "clientInfo" in init_params
                
                # Verify initialized notification was sent
                mock_send_notification.assert_called_once_with("notifications/initialized")
                
                # Verify client state
                assert self.client.initialized is True
                assert self.client.server_capabilities["tools"]["listChanged"] is True
                assert self.client.server_info["name"] == "telegram-mcp"
                
    @pytest.mark.asyncio
    async def test_list_tools(self):
        """Test tool listing functionality."""
        self.client.initialized = True
        self.client.server_capabilities = {"tools": {"listChanged": True}}
        
        tools_response = {
            "jsonrpc": "2.0",
            "id": "tools-id",
            "result": {
                "tools": [
                    {
                        "name": "get_messages",
                        "description": "Get Telegram messages",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "channel": {"type": "string"},
                                "limit": {"type": "integer"}
                            }
                        }
                    }
                ]
            }
        }
        
        with patch.object(self.client, '_send_request', new_callable=AsyncMock) as mock_send_request:
            mock_send_request.return_value = tools_response
            
            tools = await self.client.list_tools()
            
            assert len(tools) == 1
            assert tools[0]["name"] == "get_messages"
            assert tools[0]["description"] == "Get Telegram messages"
            
            mock_send_request.assert_called_once_with("tools/list")
            
    @pytest.mark.asyncio
    async def test_call_tool(self):
        """Test tool execution functionality."""
        self.client.initialized = True
        self.client.server_capabilities = {"tools": {}}
        
        tool_response = {
            "jsonrpc": "2.0",
            "id": "call-id", 
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": '[{"id": "msg1", "text": "CALL EURUSD 5M", "timestamp": 1234567890}]'
                    }
                ]
            }
        }
        
        with patch.object(self.client, '_send_request', new_callable=AsyncMock) as mock_send_request:
            mock_send_request.return_value = tool_response
            
            result = await self.client.call_tool("get_messages", {"channel": "signals", "limit": 10})
            
            assert result is not None
            assert "content" in result
            assert len(result["content"]) == 1
            assert result["content"][0]["type"] == "text"
            
            # Verify correct parameters were sent
            call_args = mock_send_request.call_args
            assert call_args[0][0] == "tools/call"
            params = call_args[0][1]
            assert params["name"] == "get_messages"
            assert params["arguments"]["channel"] == "signals"
            assert params["arguments"]["limit"] == 10
            
    def test_is_potential_signal(self):
        """Test signal detection logic."""
        # Test valid trading signal
        signal_message = {
            "text": "CALL EURUSD 5M $10 🎯85%",
            "timestamp": 1234567890
        }
        assert self.client._is_potential_signal(signal_message) is True
        
        # Test another valid signal format
        signal_message2 = {
            "text": "PUT GBPUSD 3 minutes - Signal confidence 80%", 
            "timestamp": 1234567890
        }
        assert self.client._is_potential_signal(signal_message2) is True
        
        # Test non-signal message
        normal_message = {
            "text": "Hello everyone, how are you today?",
            "timestamp": 1234567890
        }
        assert self.client._is_potential_signal(normal_message) is False
        
        # Test message with currency but no signal keywords
        partial_message = {
            "text": "USD is strong today against EUR",
            "timestamp": 1234567890
        }
        assert self.client._is_potential_signal(partial_message) is False


if __name__ == '__main__':
    pytest.main([__file__])
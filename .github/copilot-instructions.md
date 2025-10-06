<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# PocketOption Trading Bot

This is a Python trading bot for PocketOption that receives trade signals via Telegram channels using the telegram-mcp server with a built-in MCP client.

## Project Overview
- **Platform**: PocketOption trading platform
- **Signal Source**: Telegram channels
- **Communication**: MCP (Model Context Protocol) client to connect with telegram-mcp server
- **Language**: Python
- **Architecture**: Modular design with separate components for MCP client, signal processing, and trading execution

## Key Components
- MCP client for telegram-mcp server communication
- Signal parser for processing Telegram trade signals
- PocketOption API integration
- Risk management and position sizing
- Logging and monitoring
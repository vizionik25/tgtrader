#!/bin/bash

# Telegram MCP Server Startup Script

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TELEGRAM_MCP_PATH="$PROJECT_ROOT/external/telegram-mcp"

echo "🚀 Starting Telegram MCP Server..."

# Check if .env exists
if [ ! -f "$TELEGRAM_MCP_PATH/.env" ]; then
    echo "❌ Error: .env file not found in $TELEGRAM_MCP_PATH"
    echo "Please run setup_telegram_mcp.py first"
    exit 1
fi

# Check if session string is configured
if ! grep -q "TELEGRAM_SESSION_STRING=" "$TELEGRAM_MCP_PATH/.env" ||    grep -q "TELEGRAM_SESSION_STRING=$" "$TELEGRAM_MCP_PATH/.env"; then
    echo "⚠️  Warning: TELEGRAM_SESSION_STRING not configured"
    echo "Run: cd $TELEGRAM_MCP_PATH && python session_string_generator.py"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Start telegram-mcp server
cd "$TELEGRAM_MCP_PATH"

if command -v uv &> /dev/null; then
    echo "Using uv to run telegram-mcp..."
    uv run main.py
else
    echo "Using python to run telegram-mcp..."
    python main.py
fi

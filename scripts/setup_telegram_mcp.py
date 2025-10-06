#!/usr/bin/env python3
"""
Setup script for telegram-mcp server integration.
This script automates the setup of telegram-mcp server for the trading bot.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def run_command(cmd, cwd=None, check=True):
    """Run shell command and return result."""
    print(f"Running: {cmd}")
    result = subprocess.run(
        cmd, 
        shell=True, 
        cwd=cwd, 
        capture_output=True, 
        text=True, 
        check=check
    )
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)
    return result

def setup_telegram_mcp():
    """Setup telegram-mcp server."""
    project_root = Path(__file__).parent.parent
    telegram_mcp_path = project_root / "external" / "telegram-mcp"
    
    print("🚀 Setting up Telegram MCP Server...")
    
    # 1. Install dependencies in telegram-mcp
    print("\n📦 Installing telegram-mcp dependencies...")
    os.chdir(telegram_mcp_path)
    
    # Check if uv is available, otherwise use pip
    try:
        run_command("uv --version")
        run_command("uv sync")
    except subprocess.CalledProcessError:
        print("uv not found, using pip...")
        run_command("pip install -r requirements.txt")
    
    # 2. Copy environment template
    print("\n🔧 Setting up environment configuration...")
    env_example = telegram_mcp_path / ".env.example"
    env_file = telegram_mcp_path / ".env"
    
    if not env_file.exists():
        shutil.copy(env_example, env_file)
        print(f"Created {env_file}")
        print("⚠️  Please edit .env file with your Telegram API credentials")
    
    # 3. Create session string generator helper
    print("\n🔑 Setting up session string generator...")
    session_gen_path = telegram_mcp_path / "session_string_generator.py"
    if session_gen_path.exists():
        print(f"Session generator available at: {session_gen_path}")
        print("Run 'python session_string_generator.py' to generate session string")
    
    # 4. Create docker-compose override for integration
    print("\n🐳 Creating Docker integration...")
    create_docker_integration(project_root, telegram_mcp_path)
    
    # 5. Update our bot's configuration
    print("\n⚙️ Updating bot configuration...")
    update_bot_config(project_root)
    
    print("\n✅ Telegram MCP setup complete!")
    print("\n📋 Next steps:")
    print("1. Get Telegram API credentials from https://my.telegram.org/apps")
    print(f"2. Edit {env_file} with your API_ID and API_HASH")
    print(f"3. Run: cd {telegram_mcp_path} && python session_string_generator.py")
    print("4. Copy the session string to your .env file")
    print("5. Run: ./scripts/start_telegram_mcp.sh")

def create_docker_integration(project_root, telegram_mcp_path):
    """Create Docker integration for telegram-mcp."""
    
    # Create docker-compose override
    docker_override = f"""version: '3.8'

services:
  telegram-mcp:
    build:
      context: ./external/telegram-mcp
      dockerfile: Dockerfile
    container_name: tgtrader-telegram-mcp
    restart: unless-stopped
    env_file:
      - ./external/telegram-mcp/.env
    networks:
      - tgtrader-network
    ports:
      - "8001:8001"  # MCP server port
    volumes:
      - ./external/telegram-mcp/mcp_errors.log:/app/mcp_errors.log
    healthcheck:
      test: ["CMD", "python", "-c", "import asyncio; print('healthy')"]
      interval: 30s
      timeout: 10s
      retries: 3

  trading-bot:
    depends_on:
      - telegram-mcp
    environment:
      - TELEGRAM_MCP_URL=http://telegram-mcp:8001

networks:
  tgtrader-network:
    driver: bridge
"""
    
    override_path = project_root / "docker-compose.telegram-mcp.yml"
    with open(override_path, 'w') as f:
        f.write(docker_override)
    
    print(f"Created Docker integration: {override_path}")

def update_bot_config(project_root):
    """Update bot configuration for telegram-mcp integration."""
    
    config_path = project_root / "config" / "config.yaml"
    
    # Read current config
    with open(config_path, 'r') as f:
        config_content = f.read()
    
    # Add telegram-mcp configuration if not present
    if "telegram_mcp:" not in config_content:
        telegram_mcp_config = """
# Telegram MCP Server Configuration
telegram_mcp:
  url: "http://localhost:8001"  # Change to telegram-mcp:8001 for Docker
  timeout: 30
  retry_attempts: 3
  retry_delay: 5
  health_check_interval: 60
"""
        
        # Insert before the last line (if it's empty) or append
        lines = config_content.strip().split('\n')
        lines.extend(telegram_mcp_config.strip().split('\n'))
        
        with open(config_path, 'w') as f:
            f.write('\n'.join(lines) + '\n')
        
        print(f"Updated configuration: {config_path}")

def create_startup_script(project_root):
    """Create startup script for telegram-mcp."""
    
    script_content = """#!/bin/bash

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
if ! grep -q "TELEGRAM_SESSION_STRING=" "$TELEGRAM_MCP_PATH/.env" || \
   grep -q "TELEGRAM_SESSION_STRING=$" "$TELEGRAM_MCP_PATH/.env"; then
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
"""
    
    script_path = project_root / "scripts" / "start_telegram_mcp.sh"
    with open(script_path, 'w') as f:
        f.write(script_content)
    
    # Make executable
    os.chmod(script_path, 0o755)
    print(f"Created startup script: {script_path}")

def main():
    """Main setup function."""
    try:
        # Create scripts directory if it doesn't exist
        project_root = Path(__file__).parent.parent
        scripts_dir = project_root / "scripts"
        scripts_dir.mkdir(exist_ok=True)
        
        setup_telegram_mcp()
        create_startup_script(project_root)
        
        print("\n🎉 Setup completed successfully!")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
#!/bin/bash

# Setup script for TGTrader - PocketOption Trading Bot
# This script helps users configure the environment and get API keys

set -e

echo "🚀 TGTrader Setup - PocketOption Trading Bot with AI"
echo "=================================================="
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📋 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
else
    echo "📋 .env file already exists"
fi

echo ""
echo "🔑 API Key Configuration Required:"
echo ""

# Check for Gemini API key
if ! grep -q "^GEMINI_API_KEY=.*[^[:space:]]" .env 2>/dev/null; then
    echo "❌ Gemini API Key not configured"
    echo ""
    echo "🌟 How to get your Gemini API Key:"
    echo "   1. Go to: https://ai.google.dev/gemini-api"
    echo "   2. Click 'Get API Key'"
    echo "   3. Sign in with your Google account"
    echo "   4. Create a new API key"
    echo "   5. Copy the API key"
    echo ""
    echo "📝 Then update your .env file:"
    echo "   GEMINI_API_KEY=your_actual_api_key_here"
    echo ""
else
    echo "✅ Gemini API Key is configured"
fi

# Check for PocketOption credentials
if ! grep -q "^POCKETOPTION_USERNAME=.*[^[:space:]]" .env 2>/dev/null; then
    echo "❌ PocketOption credentials not configured"
    echo ""
    echo "🏦 PocketOption Account Setup:"
    echo "   1. Create account at: https://pocketoption.com"
    echo "   2. Update .env file with your credentials:"
    echo "      POCKETOPTION_USERNAME=your_username"
    echo "      POCKETOPTION_PASSWORD=your_password"
    echo "   3. Set POCKETOPTION_DEMO_MODE=true for testing"
    echo ""
else
    echo "✅ PocketOption credentials are configured"
fi

echo ""
echo "🐍 Python Environment Setup:"
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv package manager not found"
    echo ""
    echo "📦 Install uv package manager:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo "   # or"
    echo "   pip install uv"
    echo ""
    exit 1
else
    echo "✅ uv package manager found"
fi

# Install dependencies
echo "📦 Installing Python dependencies..."
if uv sync; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""
echo "🧪 Running Tests:"
echo ""

# Run tests to verify setup
if uv run pytest tests/ -v; then
    echo "✅ All tests passed"
else
    echo "⚠️  Some tests failed - this is expected if API keys are not configured"
fi

echo ""
echo "🔧 Configuration Summary:"
echo ""

# Show current configuration status
echo "Configuration file: .env"
echo ""

if grep -q "^GEMINI_API_KEY=.*[^[:space:]]" .env 2>/dev/null; then
    echo "✅ Gemini API Key: Configured"
else
    echo "❌ Gemini API Key: Not configured"
fi

if grep -q "^POCKETOPTION_USERNAME=.*[^[:space:]]" .env 2>/dev/null; then
    echo "✅ PocketOption Username: Configured"
else
    echo "❌ PocketOption Username: Not configured"
fi

if grep -q "^POCKETOPTION_PASSWORD=.*[^[:space:]]" .env 2>/dev/null; then
    echo "✅ PocketOption Password: Configured"
else
    echo "❌ PocketOption Password: Not configured"
fi

echo ""
echo "🚦 Next Steps:"
echo ""

if ! grep -q "^GEMINI_API_KEY=.*[^[:space:]]" .env 2>/dev/null || ! grep -q "^POCKETOPTION_USERNAME=.*[^[:space:]]" .env 2>/dev/null; then
    echo "1. Configure missing API keys in the .env file"
    echo "2. Run this setup script again to verify"
    echo "3. Start the trading bot with: uv run python src/main.py"
else
    echo "🎉 Setup complete! You can now:"
    echo "   • Start the bot: uv run python src/main.py"
    echo "   • Run tests: uv run pytest"
    echo "   • Check configuration: cat .env"
fi

echo ""
echo "📚 Documentation:"
echo "   • README.md - Project overview and usage"
echo "   • config/config.yaml - Detailed configuration options"
echo "   • src/ai_model/ - AI model integration details"
echo ""

echo "⚠️  Security Notes:"
echo "   • Never commit your .env file to version control"
echo "   • Keep your API keys secure and private"
echo "   • Use demo mode for testing before live trading"
echo ""

echo "Setup script completed! 🎯"
# PocketOption Trading Bot with AI Integration 🤖📈

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![AI](https://img.shields.io/badge/AI-Gemini%202.5%20Flash-orange.svg)](https://ai.google.dev/)
[![Telegram](https://img.shields.io/badge/Telegram-MCP%20Integrated-blue.svg)](https://github.com/vizionik25/telegram-mcp)

An intelligent trading bot for PocketOption that receives signals from Telegram channels, analyzes them with Google's Gemini 2.5 Flash AI, and executes trades automatically using **telegram-mcp server integration**.

## 🌟 Complete Features List

### 🤖 Advanced AI Integration
- **Gemini 2.5 Flash Model**: Latest Google AI for sophisticated signal analysis
- **Intelligent Decision Making**: AI evaluates signal quality, market conditions, and risk factors
- **Confidence Scoring**: Every trade decision includes AI confidence levels (0.0-1.0)
- **Risk Assessment**: AI-powered risk evaluation with dynamic position sizing
- **Market Sentiment Analysis**: AI analyzes trends from historical signals and market data
- **Reasoning Engine**: Detailed AI explanations for every trading decision
- **Adaptive Learning**: AI improves analysis based on market performance

### 📱 Real-Time Telegram Integration
- **telegram-mcp Server**: Built-in MCP client for seamless Telegram communication
- **Multi-Channel Monitoring**: Simultaneously monitor unlimited Telegram signal channels
- **Smart Signal Detection**: Advanced pattern matching for 15+ different signal formats
- **Real-time Processing**: Instant signal detection with <1 second processing time
- **Channel Auto-Discovery**: Automatically find and monitor trading signal channels
- **Message Filtering**: Intelligent filtering to detect only valid trading signals
- **Session Management**: Persistent Telegram sessions with automatic reconnection

### 🎯 Professional Trading Automation
- **PocketOption API**: Direct integration with PocketOption trading platform (unofficial API)
- **WebSocket Trading**: Real-time trade execution via WebSocket connections
- **Demo Mode Support**: Complete testing environment with virtual funds
- **Live Trading**: Full production trading capabilities when enabled
- **Account Monitoring**: Real-time balance and position tracking
- **Trade History**: Comprehensive logging of all executed trades
- **Performance Analytics**: Detailed trading statistics and profitability analysis

### 🛡️ Advanced Risk Management
- **Position Sizing**: Intelligent position sizing based on account balance and risk tolerance
- **Maximum Exposure**: Configurable limits on total position size and concurrent trades
- **Daily Loss Limits**: Automatic trading halt when daily loss limits are reached
- **Stop Loss Protection**: Built-in stop loss mechanisms for capital preservation
- **Confidence Thresholds**: Only execute trades when AI confidence exceeds minimum levels
- **Asset Filtering**: Restrict trading to specific assets and market conditions
- **Amount Validation**: Enforce minimum and maximum trade amounts

### 📊 Signal Processing Engine
- **Universal Parser**: Supports 15+ different Telegram signal formats
- **Asset Normalization**: Automatic conversion between different asset naming conventions
- **Direction Detection**: Intelligent detection of CALL/PUT, BUY/SELL signals
- **Expiry Time Parsing**: Support for multiple time formats (1M, 5 minutes, etc.)
- **Amount Extraction**: Parse trade amounts in various currencies and formats
- **Confidence Extraction**: Extract signal confidence levels from channel messages
- **Validation Engine**: Comprehensive signal validation before AI analysis
- **Real Channel Testing**: Tested with actual trading channels (OTC AI Navigator Pro, OTC Pro Trading Robot)

### 🔧 Configuration & Customization
- **YAML Configuration**: Complete configuration system with detailed options
- **Environment Variables**: Secure credential management via .env files
- **Asset Mapping**: Customizable asset name mapping for different signal sources
- **Trading Parameters**: Configurable trading amounts, timeframes, and strategies
- **AI Settings**: Adjustable AI temperature, confidence thresholds, and risk tolerance
- **Logging Levels**: Configurable logging with multiple output formats
- **Debug Mode**: Comprehensive debugging tools for development and troubleshooting

### 🔄 System Integration
- **MCP Protocol**: Model Context Protocol for secure client-server communication
- **Async Architecture**: High-performance asynchronous programming for scalability
- **Error Handling**: Robust error handling with automatic recovery mechanisms
- **Health Monitoring**: System health checks and automatic service recovery
- **Docker Support**: Complete Docker containerization for easy deployment
- **Git Submodules**: Integrated telegram-mcp server as a managed submodule
- **Process Management**: Coordinated startup and shutdown of all system components

### 📈 Market Data & Analysis
- **Real-time Quotes**: Live market data integration for informed trading decisions
- **Historical Analysis**: Access to historical price data for backtesting
- **Technical Indicators**: Built-in support for common technical analysis indicators
- **Market Hours**: Automatic detection of market hours and trading sessions
- **Asset Coverage**: Support for Forex, Crypto, Commodities, and Stock Indices
- **Price Alerts**: Configurable price alerts and market notifications
- **Trend Analysis**: AI-powered trend detection and market sentiment analysis

### 🔍 Monitoring & Debugging
- **Comprehensive Logging**: Detailed logs for all system components and operations
- **Real-time Dashboard**: Live monitoring of signals, trades, and performance
- **Debug Scripts**: Professional debugging tools for signal processing and AI analysis
- **Performance Metrics**: Detailed statistics on signal processing speed and accuracy
- **Error Tracking**: Comprehensive error logging with stack traces and context
- **Signal Analysis**: Tools for analyzing and debugging Telegram signal formats
- **Test Workflows**: End-to-end testing tools for complete system validation

### 🚀 Development & Deployment
- **Python 3.10+**: Modern Python with latest async/await and type hinting features
- **UV Package Manager**: Fast dependency management with UV package manager
- **Type Checking**: Complete type annotations for better code quality
- **Unit Testing**: Comprehensive test suite covering all major components
- **CI/CD Ready**: Prepared for continuous integration and deployment pipelines
- **Documentation**: Complete API documentation and setup guides
- **Version Control**: Git-based version control with automated setup scripts

### 💼 Production Features
- **High Availability**: Designed for 24/7 operation with automatic recovery
- **Scalability**: Architecture supports multiple trading accounts and signal sources
- **Security**: Secure credential management and encrypted communication
- **Backup Systems**: Automatic backup of configuration and trading data
- **Update Mechanism**: Safe update procedures without interrupting trading
- **Maintenance Mode**: Graceful shutdown and maintenance capabilities
- **Resource Optimization**: Efficient resource usage for cost-effective operation

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Telegram account and API credentials
- Google AI API key (Gemini 2.5 Flash)
- PocketOption account

### 1. Installation
```bash
git clone https://github.com/yourusername/tgtrader.git
cd tgtrader
uv sync  # or pip install -r requirements.txt
```

### 2. Setup Telegram MCP (Automated)
```bash
# Run the automated setup script
python3 scripts/setup_telegram_mcp.py
```

### 3. Configure Telegram API
```bash
# Get API credentials from https://my.telegram.org/apps
cd external/telegram-mcp
nano .env

# Add your credentials:
TELEGRAM_API_ID=your_api_id_here
TELEGRAM_API_HASH=your_api_hash_here

# Generate session string
python session_string_generator.py
# Copy the session string to .env:
TELEGRAM_SESSION_STRING=your_session_string_here
```

### 4. Configure AI and Trading
```bash
# Main environment file
cp .env.example .env
nano .env

# Add your keys:
GEMINI_API_KEY=your_gemini_api_key_here
POCKETOPTION_USERNAME=your_username
POCKETOPTION_PASSWORD=your_password
```

### 5. Start the System
```bash
# Terminal 1: Start telegram-mcp server
./scripts/start_telegram_mcp.sh

# Terminal 2: Start trading bot
uv run src/main.py
```

## 📊 Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Telegram      │    │  telegram-mcp   │    │  Trading Bot    │
│   Channels      │────▶│     Server      │────▶│   (main.py)     │
│                 │    │   (Port 8001)   │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                      │
                                                      ▼
                                              ┌─────────────────┐
                                              │  AI Analyzer    │
                                              │ (Gemini 2.5)    │
                                              └─────────────────┘
                                                      │
                                                      ▼
                                              ┌─────────────────┐
                                              │ PocketOption    │
                                              │     API         │
                                              └─────────────────┘
```

## 📁 Project Structure

```
tgtrader/
├── src/
│   ├── main.py                 # Main trading bot orchestrator
│   ├── telegram_mcp/           # Telegram MCP client integration
│   ├── ai_model/              # Gemini AI analyzer
│   ├── signal_processor/      # Signal parsing and validation
│   ├── pocketoption/          # PocketOption trading client
│   ├── risk_manager/          # Risk management
│   └── utils/                 # Utilities and helpers
├── external/
│   └── telegram-mcp/          # Git submodule: telegram-mcp server
├── scripts/
│   ├── setup_telegram_mcp.py  # Automated setup script
│   └── start_telegram_mcp.sh  # Server startup script
├── config/
│   └── config.yaml            # Main configuration
├── docker-compose.telegram-mcp.yml  # Docker integration
└── tests/                     # Unit tests
```

## 🔧 Configuration

### AI Settings
```yaml
ai:
  model: "gemini-2.5-flash"
  temperature: 0.7
  min_confidence: 0.7          # Minimum AI confidence for trade execution
  risk_tolerance: 0.6          # AI risk tolerance level
```

### Telegram MCP
```yaml
telegram_mcp:
  url: "http://localhost:8001"
  timeout: 30
  retry_attempts: 3
  health_check_interval: 60
```

### Risk Management
```yaml
risk_management:
  max_position_size: 10.0
  max_daily_loss: 100.0
  max_concurrent_trades: 5
  stop_loss_percentage: 0.05
```

## 📈 Signal Processing

The bot detects various Telegram signal formats:

```
✅ CALL EURUSD 5M $10
🔴 PUT GBPUSD 3 minutes - $15 🎯85%
Signal: CALL on USDJPY for 1 minute with $20
EURUSD CALL 2M 💰 Amount: $25
📈 BUY EUR/USD @1.0850 SL:1.0800 TP:1.0900 EXP:5min $50
```

### Supported Assets
- **Forex**: EURUSD, GBPUSD, USDJPY, USDCHF, AUDUSD, USDCAD, NZDUSD
- **Crypto**: BTCUSD, ETHUSD, LTCUSD, XRPUSD, ADAUSD
- **Commodities**: XAUUSD (Gold), XAGUSD (Silver), Oil
- **Indices**: SPX500, NAS100, GER30, UK100, JPN225

## 🤖 AI Analysis Process

1. **Signal Reception**: Raw signal from Telegram via telegram-mcp
2. **Pattern Recognition**: Extract asset, direction, amount, expiry time
3. **AI Analysis**: Gemini evaluates signal quality and market context
4. **Risk Assessment**: AI evaluates potential risks and rewards
5. **Decision Making**: AI decides BUY/SELL/HOLD with reasoning
6. **Confidence Scoring**: AI provides confidence level (0.0 to 1.0)
7. **Trade Execution**: Execute only if AI confidence meets threshold

### Example AI Analysis
```json
{
  "decision": "BUY",
  "confidence": 0.85,
  "reasoning": "Strong bullish signal on EURUSD with clear entry point and proper risk management. Current market conditions and technical indicators support this trade direction.",
  "risk_level": "MEDIUM",
  "suggested_amount": 15.0
}
```

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose -f docker-compose.telegram-mcp.yml up --build

# Or run in detached mode
docker-compose -f docker-compose.telegram-mcp.yml up -d
```

## 🧪 Testing

```bash
# Run all tests
uv run pytest

# Run specific components
uv run pytest tests/test_signal_processor.py
uv run pytest tests/test_ai_analyzer.py
uv run pytest tests/test_telegram_mcp.py

# Run with coverage
uv run pytest --cov=src
```

## 📝 Monitoring & Logging

### Log Files
- `logs/trading_bot.log`: Main application logs
- `external/telegram-mcp/mcp_errors.log`: Telegram MCP server logs

### What Gets Logged
- **Signal Processing**: All detected signals and parsing results
- **AI Decisions**: Complete AI analysis with reasoning
- **Trade Execution**: All trades and their outcomes
- **Risk Management**: Position sizing and risk assessments
- **Error Handling**: Comprehensive error tracking and recovery

## 🚦 Getting Started Checklist

- [ ] Clone repository and install dependencies
- [ ] Run `python3 scripts/setup_telegram_mcp.py`
- [ ] Get Telegram API credentials from [my.telegram.org/apps](https://my.telegram.org/apps)
- [ ] Generate Telegram session string
- [ ] Get Gemini API key from [Google AI Studio](https://ai.google.dev/)
- [ ] Configure `.env` files with your credentials
- [ ] Join some Telegram trading signal channels
- [ ] Start telegram-mcp server: `./scripts/start_telegram_mcp.sh`
- [ ] Start trading bot: `uv run src/main.py`
- [ ] Monitor logs and verify signal detection
- [ ] Enable auto-trading when ready: `auto_trade: true`

## 📋 Next Steps

1. **Complete Setup**: Follow the [Telegram MCP Status Guide](TELEGRAM_MCP_STATUS.md)
2. **Test Signal Detection**: Join trading channels and monitor detection
3. **Review AI Analysis**: Check AI decision-making quality
4. **Enable Demo Trading**: Test with virtual funds
5. **Go Live**: Enable real trading when confident

## ⚠️ Important Notes

- **Demo Mode**: Always test with demo mode first
- **Risk Management**: Never trade more than you can afford to lose
- **AI Decisions**: AI provides analysis but doesn't guarantee profits
- **Telegram Channels**: Join reputable signal providers
- **API Limits**: Monitor your API usage quotas

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- [telegram-mcp](https://github.com/chigwell/telegram-mcp) - Telegram MCP server
- [Google AI](https://ai.google.dev/) - Gemini 2.5 Flash API
- [Telethon](https://docs.telethon.dev/) - Telegram client library

---

**🚀 Ready to start?** Check the [Telegram MCP Status Guide](TELEGRAM_MCP_STATUS.md) for detailed setup instructions!
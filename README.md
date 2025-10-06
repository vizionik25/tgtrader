# PocketOption Trading Bot with AI

A Python trading bot for PocketOption that receives trade signals via Telegram channels using the telegram-mcp server and **Gemini 2.5 Flash AI** for intelligent signal analysis.

## 🤖 AI-Powered Features

- **Gemini 2.5 Flash Integration**: Advanced AI analysis of trading signals
- **Intelligent Decision Making**: AI evaluates signal quality, market conditions, and risk
- **Confidence Scoring**: Each trade decision comes with AI confidence levels
- **Risk Assessment**: AI-powered risk evaluation for each signal
- **Market Sentiment Analysis**: AI analyzes overall market trends from recent signals

## Features

- **MCP Client Integration**: Built-in MCP client to communicate with telegram-mcp server
- **AI Signal Analysis**: Gemini 2.5 Flash analyzes every signal for quality and risk
- **Signal Processing**: Intelligent parsing of Telegram trade signals
- **PocketOption API**: Direct integration with PocketOption trading platform
- **Risk Management**: Position sizing and risk controls enhanced by AI
- **Real-time Monitoring**: Comprehensive logging and trade tracking

## Architecture

```
tgtrader/
├── src/
│   ├── mcp_client/         # MCP client for telegram-mcp server
│   ├── signal_processor/   # Telegram signal parsing
│   ├── pocketoption/      # PocketOption API integration
│   ├── risk_manager/      # Risk management and position sizing
│   └── utils/             # Utilities and helpers
├── config/                # Configuration files
├── logs/                  # Log files
└── tests/                 # Unit tests
```

## Setup

### Quick Start

1. **Run the setup script**:
   ```bash
   ./setup.sh
   ```
   This will guide you through getting API keys and configuring the environment.

### Manual Setup

1. **Install dependencies using uv**:
   ```bash
   uv sync
   ```

2. **Get your Gemini API Key**:
   - Go to [Google AI Studio](https://ai.google.dev/gemini-api)
   - Click "Get API Key"
   - Sign in with your Google account
   - Create a new API key
   - Copy the API key

3. **Create environment file**:
   ```bash
   cp .env.example .env
   ```

4. **Configure your API keys in `.env`**:
   ```bash
   # Required: Gemini AI API Key
   GEMINI_API_KEY=your_gemini_api_key_here
   
   # Required: PocketOption credentials
   POCKETOPTION_USERNAME=your_username
   POCKETOPTION_PASSWORD=your_password
   POCKETOPTION_DEMO_MODE=true  # Set to false for live trading
   ```

5. **Install development dependencies (optional)**:
   ```bash
   uv sync --extra dev
   ```

6. **Configure trading settings in `config/config.yaml`**

7. **Start the telegram-mcp server (separate process)**

8. **Run the trading bot**:
   ```bash
   uv run python src/main.py
   ```

## Development

### Running Tests
```bash
uv run pytest
```

### Code Formatting
```bash
uv run black src/ tests/
```

### Type Checking
```bash
uv run mypy src/
```

### Linting
```bash
uv run flake8 src/ tests/
```

## Configuration

Create a `config/config.yaml` file with your settings:

```yaml
# AI Configuration
ai:
  model: "gemini-2.5-flash"
  temperature: 0.7
  max_tokens: 1000
  min_confidence: 0.7
  api_key: ""  # Set via GEMINI_API_KEY environment variable

# PocketOption Settings
pocketoption:
  username: "your_username"
  password: "your_password"
  demo_mode: true

# MCP Server
mcp:
  server_url: "http://localhost:3000"
  
# Risk Management (Enhanced by AI)
risk_management:
  max_position_size: 10.0
  max_daily_loss: 100.0
  ai_risk_tolerance: 0.6  # AI risk tolerance level
  
# Telegram Channels
telegram:
  channels:
    - "channel_name_1"
    - "channel_name_2"
```

## Usage

The bot will:
1. Connect to the telegram-mcp server
2. **Initialize Gemini 2.5 Flash AI model**
3. Monitor configured Telegram channels for trade signals
4. **AI analyzes each signal for quality, risk, and market conditions**
5. Parse and validate signals using traditional and AI methods
6. **AI makes intelligent trading decisions with confidence scoring**
7. Execute trades on PocketOption platform (only if AI approves)
8. Monitor positions and apply AI-enhanced risk management

### AI Decision Process

1. **Signal Reception**: Raw signal from Telegram
2. **Traditional Parsing**: Extract asset, direction, amount, expiry
3. **AI Analysis**: Gemini evaluates signal quality and market context
4. **Risk Assessment**: AI assesses potential risks and rewards
5. **Decision Making**: AI decides whether to execute, reject, or analyze further
6. **Confidence Scoring**: AI provides confidence level (0.0 to 1.0)
7. **Trade Execution**: Only execute if AI confidence meets threshold

### AI Features in Action

- **Signal Quality Assessment**: AI evaluates if the signal format and content are reliable
- **Market Context Analysis**: AI considers current market conditions and trends
- **Risk Evaluation**: AI assesses potential losses and risk factors
- **Confidence Thresholds**: Configurable minimum confidence levels for trade execution
- **Intelligent Position Sizing**: AI can suggest optimal trade amounts
- **Market Sentiment**: AI analyzes patterns across multiple signals

## License

MIT License
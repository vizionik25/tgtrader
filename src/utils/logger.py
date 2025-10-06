"""
Logging utilities for the trading bot.
"""

import logging
import logging.handlers
import structlog
from pathlib import Path
from typing import Dict, Any

from src.config.config_manager import ConfigManager


def setup_logging(config: ConfigManager) -> structlog.stdlib.BoundLogger:
    """Setup structured logging for the trading bot."""
    
    # Get logging configuration
    log_config = config.logging_config
    log_level = log_config.get('level', 'INFO')
    log_file = log_config.get('file', 'logs/trading_bot.log')
    max_size = log_config.get('max_size', '10MB')
    backup_count = log_config.get('backup_count', 5)
    
    # Create logs directory if it doesn't exist
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Convert max_size string to bytes
    size_bytes = _parse_size(max_size)
    
    # Configure standard logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),  # Console output
            logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=size_bytes,
                backupCount=backup_count
            )
        ]
    )
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="ISO"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Create and return structured logger
    logger = structlog.get_logger("trading_bot")
    logger.info("Logging system initialized", 
                level=log_level, 
                file=log_file)
    
    return logger


def _parse_size(size_str: str) -> int:
    """Parse size string (e.g., '10MB') to bytes."""
    size_str = size_str.upper().strip()
    
    multipliers = {
        'B': 1,
        'KB': 1024,
        'MB': 1024 * 1024,
        'GB': 1024 * 1024 * 1024
    }
    
    for suffix, multiplier in multipliers.items():
        if size_str.endswith(suffix):
            try:
                number = float(size_str[:-len(suffix)])
                return int(number * multiplier)
            except ValueError:
                break
    
    # Default to 10MB if parsing fails
    return 10 * 1024 * 1024


class TradingLogger:
    """Specialized logger for trading activities."""
    
    def __init__(self, config: ConfigManager):
        """Initialize trading logger."""
        self.logger = structlog.get_logger("trading")
        self.config = config
        
    def log_signal_received(self, signal_data: Dict[str, Any]):
        """Log when a trading signal is received."""
        self.logger.info("Signal received",
                        signal_id=signal_data.get('signal_id'),
                        asset=signal_data.get('asset'),
                        direction=signal_data.get('signal_type'),
                        confidence=signal_data.get('confidence'))
        
    def log_trade_executed(self, trade_result: Dict[str, Any]):
        """Log when a trade is executed."""
        self.logger.info("Trade executed",
                        trade_id=trade_result.get('trade_id'),
                        asset=trade_result.get('asset'),
                        direction=trade_result.get('direction'),
                        amount=trade_result.get('amount'),
                        success=trade_result.get('success'))
        
    def log_risk_check(self, signal_id: str, passed: bool, reason: str = ""):
        """Log risk management decisions."""
        self.logger.info("Risk check",
                        signal_id=signal_id,
                        passed=passed,
                        reason=reason)
        
    def log_error(self, component: str, error: str, **kwargs):
        """Log errors with context."""
        self.logger.error("Component error",
                         component=component,
                         error=error,
                         **kwargs)
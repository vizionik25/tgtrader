"""
Configuration manager for the trading bot.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


class ConfigManager:
    """Manages configuration loading and access."""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """Initialize configuration manager."""
        # Load environment variables
        load_dotenv()
        
        # Load configuration file
        self.config_path = Path(config_path)
        self._config = self._load_config()
        
        # Override with environment variables
        self._apply_env_overrides()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
            
        with open(self.config_path, 'r') as file:
            return yaml.safe_load(file)
            
    def _apply_env_overrides(self):
        """Apply environment variable overrides."""
        # PocketOption settings
        if os.getenv('POCKETOPTION_USERNAME'):
            self._config['pocketoption']['username'] = os.getenv('POCKETOPTION_USERNAME')
        if os.getenv('POCKETOPTION_PASSWORD'):
            self._config['pocketoption']['password'] = os.getenv('POCKETOPTION_PASSWORD')
        demo_mode_env = os.getenv('POCKETOPTION_DEMO_MODE')
        if demo_mode_env:
            self._config['pocketoption']['demo_mode'] = demo_mode_env.lower() == 'true'
            
        # MCP settings
        if os.getenv('MCP_SERVER_URL'):
            self._config['mcp']['server_url'] = os.getenv('MCP_SERVER_URL')
            
        # AI settings
        if os.getenv('GEMINI_API_KEY'):
            if 'ai' not in self._config:
                self._config['ai'] = {}
            self._config['ai']['api_key'] = os.getenv('GEMINI_API_KEY')
            
        # Logging settings
        if os.getenv('LOG_LEVEL'):
            self._config['logging']['level'] = os.getenv('LOG_LEVEL')
            
    def get(self, key_path: str, default=None):
        """Get configuration value by dot-separated key path."""
        keys = key_path.split('.')
        value = self._config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
            
    @property
    def pocketoption(self) -> Dict[str, Any]:
        """Get PocketOption configuration."""
        return self._config.get('pocketoption', {})
        
    @property
    def mcp(self) -> Dict[str, Any]:
        """Get MCP configuration."""
        return self._config.get('mcp', {})
        
    @property
    def risk_management(self) -> Dict[str, Any]:
        """Get risk management configuration."""
        return self._config.get('risk_management', {})
        
    @property
    def telegram(self) -> Dict[str, Any]:
        """Get Telegram configuration."""
        return self._config.get('telegram', {})
        
    @property
    def ai(self) -> Dict[str, Any]:
        """Get AI configuration."""
        return self._config.get('ai', {})
        
    @property
    def logging_config(self) -> Dict[str, Any]:
        """Get logging configuration."""
        return self._config.get('logging', {})
        
    @property
    def trading(self) -> Dict[str, Any]:
        """Get trading configuration."""
        return self._config.get('trading', {})
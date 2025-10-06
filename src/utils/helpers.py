"""
Utility functions and helpers for the trading bot.
"""

import json
import hashlib
from datetime import datetime
from typing import Any, Dict, Optional


def generate_signal_id(message_text: str, timestamp: datetime) -> str:
    """Generate a unique ID for a trading signal."""
    content = f"{message_text}_{timestamp.isoformat()}"
    return hashlib.md5(content.encode()).hexdigest()[:12]


def safe_float(value: Any, default: float = 0.0) -> float:
    """Safely convert value to float."""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def safe_int(value: Any, default: int = 0) -> int:
    """Safely convert value to int."""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format amount as currency string."""
    return f"${amount:.2f}" if currency == "USD" else f"{amount:.2f} {currency}"


def parse_timeframe(timeframe_str: str) -> int:
    """Parse timeframe string to minutes."""
    timeframe_str = timeframe_str.upper().strip()
    
    if timeframe_str.endswith('M'):
        return safe_int(timeframe_str[:-1], 1)
    elif timeframe_str.endswith('MIN') or timeframe_str.endswith('MINUTES'):
        return safe_int(timeframe_str.replace('MIN', '').replace('UTES', ''), 1)
    elif timeframe_str.endswith('H') or timeframe_str.endswith('HOUR'):
        hours = safe_int(timeframe_str.replace('H', '').replace('OUR', ''), 1)
        return hours * 60
    else:
        return safe_int(timeframe_str, 1)


def validate_asset_pair(asset: str) -> bool:
    """Validate if asset pair format is correct."""
    if not asset or len(asset) != 6:
        return False
    
    # Check if all characters are letters
    return asset.isalpha() and asset.isupper()


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file operations."""
    import re
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove extra spaces and dots
    filename = re.sub(r'\.+', '.', filename)
    filename = re.sub(r'\s+', '_', filename)
    return filename.strip('._')


def load_json_file(file_path: str) -> Optional[Dict[str, Any]]:
    """Safely load JSON file."""
    try:
        with open(file_path, 'r') as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, PermissionError):
        return None


def save_json_file(data: Dict[str, Any], file_path: str) -> bool:
    """Safely save data to JSON file."""
    try:
        with open(file_path, 'w') as file:
            json.dump(data, file, indent=2, default=str)
        return True
    except (PermissionError, IOError):
        return False


def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Calculate percentage change between two values."""
    if old_value == 0:
        return 0.0
    return ((new_value - old_value) / old_value) * 100


def truncate_string(text: str, max_length: int = 100) -> str:
    """Truncate string to maximum length."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def is_market_open(symbol: str = "EURUSD") -> bool:
    """Check if forex market is open (simplified check)."""
    # This is a simplified implementation
    # In production, you would check actual market hours considering holidays
    current_time = datetime.now()
    
    # Forex market is generally closed on weekends
    if current_time.weekday() >= 5:  # Saturday = 5, Sunday = 6
        return False
    
    # Very basic check - assume market is open during weekdays
    return True


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable string."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"
"""
Risk management module for controlling trading exposure.
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any
from dataclasses import dataclass

from src.config.config_manager import ConfigManager
from src.signal_processor.signal_processor import TradingSignal
from src.pocketoption.trading_client import TradeResult


@dataclass
class PositionTracker:
    """Tracks trading positions for risk management."""
    asset: str
    amount: float
    direction: str
    timestamp: datetime
    trade_id: str


class RiskManager:
    """Manages trading risk and position sizing."""
    
    def __init__(self, config: ConfigManager):
        """Initialize risk manager."""
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Risk parameters
        self.max_position_size = config.risk_management.get('max_position_size', 10.0)
        self.max_daily_loss = config.risk_management.get('max_daily_loss', 100.0)
        self.max_concurrent_trades = config.risk_management.get('max_concurrent_trades', 5)
        self.stop_loss_percentage = config.risk_management.get('stop_loss_percentage', 0.05)
        
        # Track positions and daily P&L
        self.active_positions: List[PositionTracker] = []
        self.daily_trades: List[TradeResult] = []
        self.daily_pnl = 0.0
        self.last_reset_date = datetime.now().date()
        
    def can_trade(self, signal: TradingSignal) -> bool:
        """Check if a trade can be executed based on risk parameters."""
        try:
            # Reset daily counters if new day
            self._reset_daily_counters_if_needed()
            
            # Check maximum concurrent trades
            if len(self.active_positions) >= self.max_concurrent_trades:
                self.logger.warning(f"Maximum concurrent trades reached: {self.max_concurrent_trades}")
                return False
                
            # Check position size limits
            if signal.amount > self.max_position_size:
                self.logger.warning(f"Trade amount {signal.amount} exceeds maximum position size {self.max_position_size}")
                return False
                
            # Check daily loss limit
            if self.daily_pnl <= -self.max_daily_loss:
                self.logger.warning(f"Daily loss limit reached: {self.daily_pnl}")
                return False
                
            # Check if adding this trade would exceed daily loss limit
            potential_loss = signal.amount
            if self.daily_pnl - potential_loss <= -self.max_daily_loss:
                self.logger.warning(f"Trade would exceed daily loss limit")
                return False
                
            # Check asset concentration (don't risk more than 50% on same asset)
            asset_exposure = self._calculate_asset_exposure(signal.asset)
            if asset_exposure + signal.amount > self.max_position_size * 0.5:
                self.logger.warning(f"Asset concentration limit exceeded for {signal.asset}")
                return False
                
            # Check signal confidence threshold
            min_confidence = 0.6  # Minimum 60% confidence
            if signal.confidence < min_confidence:
                self.logger.warning(f"Signal confidence {signal.confidence} below threshold {min_confidence}")
                return False
                
            return True
            
        except Exception as e:
            self.logger.error(f"Error in risk check: {e}")
            return False
            
    def update_positions(self, trade_result: TradeResult):
        """Update position tracking after trade execution."""
        try:
            if not trade_result.success:
                return
                
            # Add to active positions
            position = PositionTracker(
                asset=trade_result.asset,
                amount=trade_result.amount,
                direction=trade_result.direction,
                timestamp=trade_result.timestamp,
                trade_id=trade_result.trade_id
            )
            
            self.active_positions.append(position)
            self.daily_trades.append(trade_result)
            
            self.logger.info(f"Added position: {position.asset} {position.direction} ${position.amount}")
            
            # Clean up expired positions (assuming binary options expire quickly)
            self._cleanup_expired_positions()
            
        except Exception as e:
            self.logger.error(f"Error updating positions: {e}")
            
    def update_trade_result(self, trade_id: str, profit_loss: float):
        """Update P&L for a completed trade."""
        try:
            # Find and remove the position
            for i, position in enumerate(self.active_positions):
                if position.trade_id == trade_id:
                    self.active_positions.pop(i)
                    break
                    
            # Update daily P&L
            self.daily_pnl += profit_loss
            
            self.logger.info(f"Trade {trade_id} completed with P&L: ${profit_loss:.2f}. Daily P&L: ${self.daily_pnl:.2f}")
            
        except Exception as e:
            self.logger.error(f"Error updating trade result: {e}")
            
    def _calculate_asset_exposure(self, asset: str) -> float:
        """Calculate current exposure for a specific asset."""
        exposure = 0.0
        for position in self.active_positions:
            if position.asset == asset:
                exposure += position.amount
        return exposure
        
    def _cleanup_expired_positions(self):
        """Remove expired positions from tracking."""
        # Binary options typically expire in 1-60 minutes
        # Remove positions older than 2 hours to be safe
        cutoff_time = datetime.now() - timedelta(hours=2)
        
        initial_count = len(self.active_positions)
        self.active_positions = [
            pos for pos in self.active_positions 
            if pos.timestamp > cutoff_time
        ]
        
        removed_count = initial_count - len(self.active_positions)
        if removed_count > 0:
            self.logger.debug(f"Cleaned up {removed_count} expired positions")
            
    def _reset_daily_counters_if_needed(self):
        """Reset daily counters if it's a new day."""
        current_date = datetime.now().date()
        
        if current_date > self.last_reset_date:
            self.daily_pnl = 0.0
            self.daily_trades.clear()
            self.last_reset_date = current_date
            self.logger.info("Reset daily counters for new trading day")
            
    def get_risk_summary(self) -> Dict[str, Any]:
        """Get current risk management summary."""
        try:
            self._reset_daily_counters_if_needed()
            
            # Calculate asset exposures
            asset_exposures = {}
            for position in self.active_positions:
                if position.asset not in asset_exposures:
                    asset_exposures[position.asset] = 0.0
                asset_exposures[position.asset] += position.amount
                
            return {
                'active_positions': len(self.active_positions),
                'max_concurrent_trades': self.max_concurrent_trades,
                'daily_pnl': self.daily_pnl,
                'max_daily_loss': self.max_daily_loss,
                'daily_trades_count': len(self.daily_trades),
                'asset_exposures': asset_exposures,
                'total_exposure': sum(pos.amount for pos in self.active_positions),
                'risk_utilization': len(self.active_positions) / self.max_concurrent_trades
            }
            
        except Exception as e:
            self.logger.error(f"Error generating risk summary: {e}")
            return {}
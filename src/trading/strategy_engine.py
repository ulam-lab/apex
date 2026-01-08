"""
Trading strategy engine for automated cryptocurrency trading.

This module orchestrates market analysis, signal generation, and trade execution
to implement automated trading strategies.
"""

import logging
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from .exchange_client import ExchangeClient, Order
from .market_analyzer import MarketAnalyzer, MarketData, TradingSignal

logger = logging.getLogger(__name__)


@dataclass
class StrategyConfig:
    """Configuration for trading strategy."""

    max_positions: int = 3
    position_size: float = 30.0  # USDT per position
    max_daily_loss: float = 10.0  # Maximum daily loss in USDT
    min_confidence: float = 0.6  # Minimum confidence for trade execution
    stop_loss_percent: float = 3.0  # Stop loss percentage
    take_profit_percent: float = 5.0  # Take profit percentage
    trading_interval: int = 300  # Trading interval in seconds (5 minutes)


class TradingStrategyEngine:
    """Main trading strategy engine for automated cryptocurrency trading."""

    def __init__(
        self, initial_capital: float = 100.0, config: Optional[StrategyConfig] = None
    ):
        """
        Initialize the trading strategy engine.

        Args:
            initial_capital: Starting capital in USDT
            config: Strategy configuration
        """
        self.config = config or StrategyConfig()
        self.analyzer = MarketAnalyzer(initial_capital)
        self.exchange = ExchangeClient(testnet=True)

        self.active_positions: Dict[str, Dict] = {}
        self.daily_pnl = 0.0
        self.last_trade_time = datetime.now()
        self.is_running = False

        logger.info(f"TradingStrategyEngine initialized with {initial_capital} USDT")

    def start_trading(self) -> None:
        """Start the automated trading process."""
        if self.is_running:
            logger.warning("Trading engine is already running")
            return

        self.is_running = True
        logger.info("Starting automated trading...")

        try:
            while self.is_running:
                self._trading_cycle()
                time.sleep(self.config.trading_interval)
        except KeyboardInterrupt:
            logger.info("Trading stopped by user")
        except Exception as e:
            logger.error(f"Trading error: {e}")
        finally:
            self.stop_trading()

    def stop_trading(self) -> None:
        """Stop the automated trading process."""
        self.is_running = False
        logger.info("Trading engine stopped")

    def _trading_cycle(self) -> None:
        """Execute one trading cycle."""
        logger.debug("Starting trading cycle...")

        # 1. Get market data
        symbols = self.exchange.get_trading_pairs()
        market_data = self.exchange.get_market_data(symbols[:5])  # Focus on top 5 pairs

        if not market_data:
            logger.warning("No market data available")
            return

        # 2. Generate trading signals
        signals = self.analyzer.generate_trading_signals(market_data)

        if not signals:
            logger.debug("No trading signals generated")
            return

        # 3. Filter and execute signals
        self._process_signals(signals)

        # 4. Manage existing positions
        self._manage_positions(market_data)

        # 5. Update portfolio status
        self._update_portfolio_status()

    def _process_signals(self, signals: List[TradingSignal]) -> None:
        """Process and execute trading signals."""
        for signal in signals:
            # Check if we should execute this signal
            if not self._should_execute_signal(signal):
                continue

            # Check position limits
            if len(self.active_positions) >= self.config.max_positions:
                logger.debug("Maximum positions reached, skipping signal")
                continue

            # Execute the trade
            self._execute_signal(signal)

    def _should_execute_signal(self, signal: TradingSignal) -> bool:
        """Determine if a signal should be executed."""
        # Check confidence level
        if signal.confidence < self.config.min_confidence:
            logger.debug(f"Signal confidence too low: {signal.confidence:.2f}")
            return False

        # Check if we already have a position in this symbol
        if signal.symbol in self.active_positions:
            logger.debug(f"Already have position in {signal.symbol}")
            return False

        # Check daily loss limit
        if self.daily_pnl <= -self.config.max_daily_loss:
            logger.warning(f"Daily loss limit reached: {self.daily_pnl:.2f}")
            return False

        # Check trading frequency
        time_since_last_trade = datetime.now() - self.last_trade_time
        if (
            time_since_last_trade.total_seconds() < 60
        ):  # Minimum 1 minute between trades
            logger.debug("Trading too frequently")
            return False

        return True

    def _execute_signal(self, signal: TradingSignal) -> None:
        """Execute a trading signal."""
        try:
            # Calculate position size
            position_size = min(
                self.config.position_size, self.analyzer.current_capital
            )

            if position_size < 10:  # Minimum position size
                logger.warning("Insufficient capital for new position")
                return

            # Create order
            order = Order(
                symbol=signal.symbol,
                side="buy" if signal.action == "BUY" else "sell",
                amount=position_size,
                order_type="market",
            )

            # Place order
            if self.exchange.place_order(order):
                # Record position
                self.active_positions[signal.symbol] = {
                    "entry_price": signal.price_target,
                    "amount": position_size,
                    "stop_loss": signal.stop_loss,
                    "take_profit": signal.price_target,
                    "entry_time": datetime.now(),
                    "signal": signal,
                }

                self.last_trade_time = datetime.now()
                logger.info(f"Executed {signal.action} signal for {signal.symbol}")
            else:
                logger.error(f"Failed to place order for {signal.symbol}")

        except Exception as e:
            logger.error(f"Error executing signal: {e}")

    def _manage_positions(self, market_data: List[MarketData]) -> None:
        """Manage existing positions (stop loss, take profit)."""
        current_prices = {data.symbol: data.price for data in market_data}

        positions_to_close = []

        for symbol, position in self.active_positions.items():
            current_price = current_prices.get(symbol)
            if not current_price:
                continue

            entry_price = position["entry_price"]
            stop_loss = position["stop_loss"]
            take_profit = position["take_profit"]

            # Check stop loss
            if current_price <= stop_loss:
                logger.info(f"Stop loss triggered for {symbol} at {current_price}")
                positions_to_close.append((symbol, "stop_loss"))

            # Check take profit
            elif current_price >= take_profit:
                logger.info(f"Take profit triggered for {symbol} at {current_price}")
                positions_to_close.append((symbol, "take_profit"))

        # Close positions
        for symbol, reason in positions_to_close:
            self._close_position(symbol, reason)

    def _close_position(self, symbol: str, reason: str) -> None:
        """Close a trading position."""
        if symbol not in self.active_positions:
            return

        position = self.active_positions[symbol]

        # Create sell order
        order = Order(
            symbol=symbol, side="sell", amount=position["amount"], order_type="market"
        )

        if self.exchange.place_order(order):
            # Calculate P&L
            entry_price = position["entry_price"]
            current_price = position["take_profit"]  # Simplified
            pnl = (current_price - entry_price) / entry_price * position["amount"]

            self.daily_pnl += pnl
            del self.active_positions[symbol]

            logger.info(f"Closed position {symbol} ({reason}): P&L = {pnl:.2f} USDT")
        else:
            logger.error(f"Failed to close position {symbol}")

    def _update_portfolio_status(self) -> None:
        """Update and log portfolio status."""
        status = self.analyzer.get_portfolio_status()
        status["active_positions"] = len(self.active_positions)
        status["daily_pnl"] = self.daily_pnl

        logger.info(f"Portfolio Status: {status}")

    def get_strategy_performance(self) -> Dict[str, Any]:
        """Get comprehensive strategy performance metrics."""
        portfolio = self.analyzer.get_portfolio_status()

        return {
            "portfolio": portfolio,
            "active_positions": self.active_positions,
            "daily_pnl": self.daily_pnl,
            "config": {
                "max_positions": self.config.max_positions,
                "position_size": self.config.position_size,
                "max_daily_loss": self.config.max_daily_loss,
                "min_confidence": self.config.min_confidence,
            },
            "exchange_info": self.exchange.get_exchange_info(),
            "last_update": datetime.now(),
        }

    def emergency_stop(self) -> None:
        """Emergency stop - close all positions immediately."""
        logger.warning("Emergency stop triggered - closing all positions")

        for symbol in list(self.active_positions.keys()):
            self._close_position(symbol, "emergency_stop")

        self.stop_trading()

    def reset_daily_pnl(self) -> None:
        """Reset daily P&L (call at start of new day)."""
        self.daily_pnl = 0.0
        logger.info("Daily P&L reset")

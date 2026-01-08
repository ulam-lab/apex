"""
Futures Grid Trading Strategy for Apex

This module implements grid trading strategy specifically for futures markets,
with support for leverage, cross margin, and position management.
"""

import logging
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from trading.exchanges.binance_futures_client import (
    BinanceFuturesClient,
    FuturesConfig,
    FuturesPosition,
)

logger = logging.getLogger(__name__)


@dataclass
class FuturesGridConfig:
    """Configuration for futures grid trading."""

    symbol: str = "BTC/USDT"
    initial_capital: float = 1000.0
    grid_levels: int = 10
    grid_spacing: float = 0.02  # 2% spacing
    leverage: int = 1  # 1x leverage (no leverage)
    margin_mode: str = "cross"  # "cross" or "isolated"
    position_size_per_grid: float = 0.1  # 10% of capital per grid level
    max_positions: int = 5  # Maximum concurrent positions
    stop_loss_percent: float = 0.05  # 5% stop loss
    take_profit_percent: float = 0.03  # 3% take profit


class FuturesGridTradingManager:
    """
    Futures Grid Trading Manager.

    Manages grid trading strategy for futures markets with leverage and margin management.
    """

    def __init__(self, config: FuturesGridConfig, futures_client: BinanceFuturesClient):
        """
        Initialize futures grid trading manager.

        Args:
            config: Grid trading configuration
            futures_client: Binance futures client
        """
        self.config = config
        self.futures_client = futures_client
        self.is_running = False
        self.start_time = None

        # Grid management
        self.grid_levels = []
        self.active_orders = {}
        self.positions = []
        self.trades_history = []

        # Performance tracking
        self.total_profit = 0.0
        self.total_trades = 0
        self.winning_trades = 0

        logger.info("=" * 60)
        logger.info("🚀 Futures Grid Trading Manager Initialized")
        logger.info("=" * 60)
        logger.info(f"Symbol: {config.symbol}")
        logger.info(f"Initial Capital: {config.initial_capital} USDT")
        logger.info(f"Grid Levels: {config.grid_levels}")
        logger.info(f"Grid Spacing: {config.grid_spacing * 100}%")
        logger.info(f"Leverage: {config.leverage}x")
        logger.info(f"Margin Mode: {config.margin_mode}")
        logger.info(f"Position Size per Grid: {config.position_size_per_grid * 100}%")
        logger.info("=" * 60)

    def start_trading(self, current_price: float) -> None:
        """
        Start futures grid trading.

        Args:
            current_price: Current market price
        """
        try:
            logger.info("Starting futures grid trading")

            # Set leverage and margin mode
            self.futures_client.set_leverage(self.config.symbol, self.config.leverage)
            self.futures_client.set_margin_mode(
                self.config.symbol, self.config.margin_mode
            )

            # Calculate grid levels
            self._calculate_grid_levels(current_price)

            # Place initial grid orders
            self._place_initial_grid_orders()

            self.is_running = True
            self.start_time = datetime.now()

            logger.info("Futures grid trading started successfully")

        except Exception as e:
            logger.error(f"Failed to start futures grid trading: {e}")
            raise

    def stop_trading(self) -> None:
        """Stop futures grid trading."""
        logger.info("Stopping futures grid trading")

        self.is_running = False

        # Cancel all open orders
        self._cancel_all_orders()

        # Close all positions
        self._close_all_positions()

        # Log final performance
        self._log_final_performance()

    def update(self, current_price: float) -> List[Dict]:
        """
        Update grid trading with current price.

        Args:
            current_price: Current market price

        Returns:
            List of executed trades
        """
        if not self.is_running:
            return []

        executed_trades = []

        try:
            # Check for filled orders
            filled_orders = self._check_filled_orders()

            for order in filled_orders:
                trade = self._process_filled_order(order, current_price)
                if trade:
                    executed_trades.append(trade)

            # Rebalance grid if needed
            self._rebalance_grid(current_price)

            # Check for stop loss and take profit
            self._check_risk_management(current_price)

        except Exception as e:
            logger.error(f"Error in grid trading update: {e}")

        return executed_trades

    def _calculate_grid_levels(self, current_price: float) -> None:
        """Calculate grid levels around current price."""
        self.grid_levels = []

        # Calculate price range
        total_range = self.config.grid_spacing * self.config.grid_levels
        half_range = total_range / 2

        min_price = current_price * (1 - half_range)
        max_price = current_price * (1 + half_range)

        # Create grid levels
        for i in range(self.config.grid_levels):
            price = min_price + (max_price - min_price) * i / (
                self.config.grid_levels - 1
            )
            self.grid_levels.append(price)

        logger.info(f"Calculated {len(self.grid_levels)} grid levels")
        logger.info(f"Price range: {min_price:.2f} - {max_price:.2f}")

    def _place_initial_grid_orders(self) -> None:
        """Place initial grid orders."""
        try:
            current_price = self.futures_client.get_ticker(self.config.symbol)[
                "last_price"
            ]

            for i, grid_price in enumerate(self.grid_levels):
                if grid_price < current_price:
                    # Place buy order below current price
                    order = self._place_grid_order("buy", grid_price, i)
                else:
                    # Place sell order above current price
                    order = self._place_grid_order("sell", grid_price, i)

                if order:
                    self.active_orders[order.order_id] = {
                        "order": order,
                        "grid_level": i,
                        "price": grid_price,
                    }

            logger.info(f"Placed {len(self.active_orders)} initial grid orders")

        except Exception as e:
            logger.error(f"Failed to place initial grid orders: {e}")

    def _place_grid_order(
        self, side: str, price: float, grid_level: int
    ) -> Optional[object]:
        """Place a grid order."""
        try:
            # Calculate position size
            position_size = (
                self.config.initial_capital * self.config.position_size_per_grid
            )

            # Adjust for leverage
            if self.config.leverage > 1:
                position_size = position_size / self.config.leverage

            # Place order
            order = self.futures_client.place_futures_order(
                symbol=self.config.symbol,
                side=side,
                amount=position_size,
                price=price,
                order_type="limit",
            )

            logger.info(f"Placed {side.upper()} order: {order.order_id} at {price:.2f}")
            return order

        except Exception as e:
            logger.error(f"Failed to place grid order: {e}")
            return None

    def _check_filled_orders(self) -> List[object]:
        """Check for filled orders."""
        filled_orders = []

        for order_id, order_info in list(self.active_orders.items()):
            try:
                # Get order status
                order_status = self.futures_client.exchange.fetch_order(
                    order_id, self.config.symbol
                )

                if order_status["status"] == "closed":
                    filled_orders.append(order_info["order"])
                    del self.active_orders[order_id]

            except Exception as e:
                logger.error(f"Failed to check order status: {e}")

        return filled_orders

    def _process_filled_order(
        self, order: object, current_price: float
    ) -> Optional[Dict]:
        """Process a filled order."""
        try:
            # Calculate profit/loss
            if order.side == "buy":
                # We bought, so we're long
                pnl = (current_price - order.price) * order.amount
            else:
                # We sold, so we're short
                pnl = (order.price - current_price) * order.amount

            # Record trade
            trade = {
                "timestamp": datetime.now(),
                "side": order.side,
                "price": order.price,
                "amount": order.amount,
                "pnl": pnl,
                "current_price": current_price,
            }

            self.trades_history.append(trade)
            self.total_trades += 1

            if pnl > 0:
                self.winning_trades += 1

            self.total_profit += pnl

            logger.info(
                f"Trade executed: {order.side} {order.amount} at {order.price:.2f}, PnL: {pnl:.2f}"
            )

            return trade

        except Exception as e:
            logger.error(f"Failed to process filled order: {e}")
            return None

    def _rebalance_grid(self, current_price: float) -> None:
        """Rebalance the grid after trades."""
        try:
            # Place opposite orders for filled positions
            for trade in self.trades_history[-len(self.active_orders) :]:
                if trade["side"] == "buy":
                    # We bought, place sell order
                    opposite_price = trade["price"] * (1 + self.config.grid_spacing)
                    self._place_grid_order(
                        "sell", opposite_price, len(self.grid_levels)
                    )
                else:
                    # We sold, place buy order
                    opposite_price = trade["price"] * (1 - self.config.grid_spacing)
                    self._place_grid_order("buy", opposite_price, len(self.grid_levels))

        except Exception as e:
            logger.error(f"Failed to rebalance grid: {e}")

    def _check_risk_management(self, current_price: float) -> None:
        """Check stop loss and take profit levels."""
        try:
            positions = self.futures_client.get_positions(self.config.symbol)

            for position in positions:
                # Calculate PnL percentage
                if position.side == "long":
                    pnl_percent = (
                        current_price - position.entry_price
                    ) / position.entry_price
                else:
                    pnl_percent = (
                        position.entry_price - current_price
                    ) / position.entry_price

                # Check stop loss
                if pnl_percent <= -self.config.stop_loss_percent:
                    logger.warning(f"Stop loss triggered for {position.symbol}")
                    self._close_position(position)

                # Check take profit
                elif pnl_percent >= self.config.take_profit_percent:
                    logger.info(f"Take profit triggered for {position.symbol}")
                    self._close_position(position)

        except Exception as e:
            logger.error(f"Failed to check risk management: {e}")

    def _close_position(self, position: FuturesPosition) -> None:
        """Close a specific position."""
        try:
            side = "sell" if position.side == "long" else "buy"

            self.futures_client.place_futures_order(
                symbol=position.symbol,
                side=side,
                amount=position.size,
                order_type="market",
            )

            logger.info(
                f"Closed {position.side} position: {position.size} {position.symbol}"
            )

        except Exception as e:
            logger.error(f"Failed to close position: {e}")

    def _cancel_all_orders(self) -> None:
        """Cancel all open orders."""
        try:
            for order_id in list(self.active_orders.keys()):
                self.futures_client.cancel_order(order_id, self.config.symbol)

            logger.info("Cancelled all open orders")

        except Exception as e:
            logger.error(f"Failed to cancel orders: {e}")

    def _close_all_positions(self) -> None:
        """Close all open positions."""
        try:
            positions = self.futures_client.get_positions(self.config.symbol)

            for position in positions:
                self._close_position(position)

            logger.info("Closed all positions")

        except Exception as e:
            logger.error(f"Failed to close positions: {e}")

    def _log_final_performance(self) -> None:
        """Log final performance metrics."""
        try:
            runtime_hours = (
                (datetime.now() - self.start_time).total_seconds() / 3600
                if self.start_time
                else 0
            )

            performance = {
                "total_profit": self.total_profit,
                "total_return_percent": (
                    self.total_profit / self.config.initial_capital
                )
                * 100,
                "hourly_return_percent": (
                    self.total_profit / self.config.initial_capital
                )
                * 100
                / max(runtime_hours, 1),
                "total_trades": self.total_trades,
                "win_rate_percent": (self.winning_trades / max(self.total_trades, 1))
                * 100,
                "active_positions": len(
                    self.futures_client.get_positions(self.config.symbol)
                ),
                "runtime_hours": runtime_hours,
                "current_price": self.futures_client.get_ticker(self.config.symbol)[
                    "last_price"
                ],
                "grid_levels": self.config.grid_levels,
                "active_levels": len(self.active_orders),
            }

            logger.info(f"Final performance: {performance}")

        except Exception as e:
            logger.error(f"Failed to log final performance: {e}")

    def get_status(self) -> Dict:
        """Get current status of futures grid trading."""
        try:
            positions = self.futures_client.get_positions(self.config.symbol)
            account_info = self.futures_client.get_account_info()

            runtime_hours = (
                (datetime.now() - self.start_time).total_seconds() / 3600
                if self.start_time
                else 0
            )

            status = {
                "is_running": self.is_running,
                "symbol": self.config.symbol,
                "leverage": self.config.leverage,
                "margin_mode": self.config.margin_mode,
                "total_profit": self.total_profit,
                "total_return_percent": (
                    self.total_profit / self.config.initial_capital
                )
                * 100,
                "total_trades": self.total_trades,
                "win_rate_percent": (self.winning_trades / max(self.total_trades, 1))
                * 100,
                "active_positions": len(positions),
                "open_orders": len(self.active_orders),
                "runtime_hours": runtime_hours,
                "account_info": account_info,
                "positions": [
                    {
                        "side": pos.side,
                        "size": pos.size,
                        "entry_price": pos.entry_price,
                        "unrealized_pnl": pos.unrealized_pnl,
                    }
                    for pos in positions
                ],
            }

            return status

        except Exception as e:
            logger.error(f"Failed to get status: {e}")
            return {"error": str(e)}

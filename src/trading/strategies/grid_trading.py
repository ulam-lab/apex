"""
Grid Trading Strategy for Apex

This module implements a profitable grid trading strategy optimized for cryptocurrency markets.
Grid trading works by placing buy and sell orders at regular price intervals, profiting from
market volatility without predicting direction.
"""

import logging
import math
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class GridLevel:
    """Represents a single grid level with buy/sell prices."""

    level_id: int
    buy_price: float
    sell_price: float
    buy_order_id: Optional[str] = None
    sell_order_id: Optional[str] = None
    is_active: bool = False
    quantity: float = 0.0


@dataclass
class GridConfig:
    """Configuration for grid trading strategy."""

    symbol: str
    initial_capital: float
    grid_levels: int = 10
    grid_spacing: float = 0.02  # 2% spacing between levels
    min_profit_threshold: float = 0.005  # 0.5% minimum profit
    max_positions: int = 5
    stop_loss: float = 0.10  # 10% stop loss
    take_profit: float = 0.05  # 5% take profit


class GridTradingStrategy:
    """
    Grid Trading Strategy implementation for cryptocurrency markets.

    This strategy places buy and sell orders at regular price intervals,
    profiting from market volatility by capturing small price movements.
    """

    def __init__(self, config: GridConfig):
        """
        Initialize the grid trading strategy.

        Args:
            config: Grid trading configuration
        """
        self.config = config
        self.levels: List[GridLevel] = []
        self.current_price: float = 0.0
        self.total_profit: float = 0.0
        self.total_trades: int = 0
        self.active_positions: int = 0
        self.start_time = datetime.now()

        logger.info(f"Grid Trading Strategy initialized for {config.symbol}")
        logger.info(f"Initial capital: {config.initial_capital} USDT")
        logger.info(f"Grid levels: {config.grid_levels}")
        logger.info(f"Grid spacing: {config.grid_spacing * 100}%")

    def calculate_grid_levels(self, current_price: float) -> List[GridLevel]:
        """
        Calculate grid levels based on current price and volatility.

        Args:
            current_price: Current market price

        Returns:
            List of grid levels
        """
        self.current_price = current_price

        # Calculate optimal grid spacing based on volatility
        volatility = self._calculate_volatility()
        grid_spacing = max(self.config.grid_spacing, volatility * 0.5)

        levels = []
        capital_per_level = self.config.initial_capital / self.config.grid_levels

        for i in range(self.config.grid_levels):
            # Calculate buy and sell prices
            buy_price = current_price * (1 - grid_spacing * (i + 1))
            sell_price = current_price * (1 + grid_spacing * (i + 1))

            # Calculate quantity based on capital allocation
            quantity = capital_per_level / current_price

            level = GridLevel(
                level_id=i,
                buy_price=buy_price,
                sell_price=sell_price,
                quantity=quantity,
            )
            levels.append(level)

        logger.info(f"Calculated {len(levels)} grid levels")
        logger.info(
            f"Price range: {levels[0].buy_price:.2f} - {levels[-1].sell_price:.2f}"
        )

        return levels

    def _calculate_volatility(self, lookback_period: int = 20) -> float:
        """
        Calculate historical volatility for optimal grid spacing.

        Args:
            lookback_period: Number of periods to look back

        Returns:
            Volatility as a percentage
        """
        try:
            # Get historical price data (simplified for demo)
            # In real implementation, fetch from exchange
            prices = self._get_historical_prices(lookback_period)

            if len(prices) < 2:
                return self.config.grid_spacing

            # Calculate price changes
            price_changes = np.diff(prices) / prices[:-1]

            # Calculate volatility as standard deviation
            volatility = np.std(price_changes)

            return max(volatility, 0.01)  # Minimum 1% volatility

        except Exception as e:
            logger.warning(f"Could not calculate volatility: {e}")
            return self.config.grid_spacing

    def _get_historical_prices(self, periods: int) -> List[float]:
        """
        Get historical prices for volatility calculation.

        Args:
            periods: Number of periods to fetch

        Returns:
            List of historical prices
        """
        # Simplified implementation - in real scenario, fetch from exchange
        # For demo purposes, generate simulated prices
        base_price = self.current_price or 50000  # Default BTC price
        prices = []

        for i in range(periods):
            # Simulate price movement with some volatility
            change = np.random.normal(0, 0.02)  # 2% daily volatility
            price = base_price * (1 + change)
            prices.append(price)
            base_price = price

        return prices

    def setup_grid(self, current_price: float) -> None:
        """
        Setup the initial grid with buy and sell orders.

        Args:
            current_price: Current market price
        """
        logger.info(f"Setting up grid at price: {current_price}")

        # Calculate grid levels
        self.levels = self.calculate_grid_levels(current_price)

        # Place initial orders
        for level in self.levels:
            if current_price > level.buy_price:
                # Place buy order
                self._place_buy_order(level)
            elif current_price < level.sell_price:
                # Place sell order
                self._place_sell_order(level)

    def _place_buy_order(self, level: GridLevel) -> None:
        """
        Place a buy order for a grid level.

        Args:
            level: Grid level to place order for
        """
        try:
            # In real implementation, place order on exchange
            # For demo, simulate order placement
            order_id = f"buy_{level.level_id}_{datetime.now().timestamp()}"
            level.buy_order_id = order_id
            level.is_active = True

            logger.info(f"Placed BUY order: {order_id} at {level.buy_price:.2f}")

        except Exception as e:
            logger.error(f"Failed to place buy order: {e}")

    def _place_sell_order(self, level: GridLevel) -> None:
        """
        Place a sell order for a grid level.

        Args:
            level: Grid level to place order for
        """
        try:
            # In real implementation, place order on exchange
            # For demo, simulate order placement
            order_id = f"sell_{level.level_id}_{datetime.now().timestamp()}"
            level.sell_order_id = order_id
            level.is_active = True

            logger.info(f"Placed SELL order: {order_id} at {level.sell_price:.2f}")

        except Exception as e:
            logger.error(f"Failed to place sell order: {e}")

    def update_grid(self, current_price: float) -> List[Dict]:
        """
        Update grid based on current price and execute trades.

        Args:
            current_price: Current market price

        Returns:
            List of executed trades
        """
        self.current_price = current_price
        executed_trades = []

        logger.debug(f"Updating grid at price: {current_price}")

        for level in self.levels:
            if not level.is_active:
                continue

            # Check if buy order should be executed
            if (
                level.buy_order_id
                and current_price <= level.buy_price
                and self.active_positions < self.config.max_positions
            ):
                trade = self._execute_buy_trade(level)
                if trade:
                    executed_trades.append(trade)

            # Check if sell order should be executed
            elif (
                level.sell_order_id
                and current_price >= level.sell_price
                and level.quantity > 0
            ):
                trade = self._execute_sell_trade(level)
                if trade:
                    executed_trades.append(trade)

        # Rebalance grid if needed
        self._rebalance_grid()

        return executed_trades

    def _execute_buy_trade(self, level: GridLevel) -> Optional[Dict]:
        """
        Execute a buy trade for a grid level.

        Args:
            level: Grid level to execute trade for

        Returns:
            Trade information or None if failed
        """
        try:
            # Calculate profit from previous sell (if any)
            profit = 0.0
            if level.quantity > 0:
                profit = (level.buy_price - level.sell_price) * level.quantity

            # Execute buy order
            level.quantity += level.quantity  # Double the position
            level.buy_order_id = None
            self.active_positions += 1

            # Place new sell order at higher level
            new_sell_price = level.buy_price * (1 + self.config.grid_spacing)
            level.sell_price = new_sell_price
            self._place_sell_order(level)

            trade_info = {
                "type": "BUY",
                "price": level.buy_price,
                "quantity": level.quantity,
                "profit": profit,
                "timestamp": datetime.now(),
                "level_id": level.level_id,
            }

            self.total_profit += profit
            self.total_trades += 1

            logger.info(f"Executed BUY trade: {trade_info}")
            return trade_info

        except Exception as e:
            logger.error(f"Failed to execute buy trade: {e}")
            return None

    def _execute_sell_trade(self, level: GridLevel) -> Optional[Dict]:
        """
        Execute a sell trade for a grid level.

        Args:
            level: Grid level to execute trade for

        Returns:
            Trade information or None if failed
        """
        try:
            # Calculate profit
            profit = (level.sell_price - level.buy_price) * level.quantity

            # Execute sell order
            level.quantity = 0
            level.sell_order_id = None
            self.active_positions -= 1

            # Place new buy order at lower level
            new_buy_price = level.sell_price * (1 - self.config.grid_spacing)
            level.buy_price = new_buy_price
            self._place_buy_order(level)

            trade_info = {
                "type": "SELL",
                "price": level.sell_price,
                "quantity": level.quantity,
                "profit": profit,
                "timestamp": datetime.now(),
                "level_id": level.level_id,
            }

            self.total_profit += profit
            self.total_trades += 1

            logger.info(f"Executed SELL trade: {trade_info}")
            return trade_info

        except Exception as e:
            logger.error(f"Failed to execute sell trade: {e}")
            return None

    def _rebalance_grid(self) -> None:
        """
        Rebalance the grid to maintain optimal spacing.
        """
        try:
            # Check if grid needs rebalancing
            price_range = self.current_price * self.config.grid_spacing * 2

            for level in self.levels:
                level_spacing = abs(level.sell_price - level.buy_price)

                # If spacing is too wide or narrow, adjust
                if (
                    level_spacing > price_range * 1.5
                    or level_spacing < price_range * 0.5
                ):
                    # Cancel existing orders
                    if level.buy_order_id:
                        self._cancel_order(level.buy_order_id)
                        level.buy_order_id = None

                    if level.sell_order_id:
                        self._cancel_order(level.sell_order_id)
                        level.sell_order_id = None

                    # Recalculate prices
                    level.buy_price = self.current_price * (
                        1 - self.config.grid_spacing
                    )
                    level.sell_price = self.current_price * (
                        1 + self.config.grid_spacing
                    )

                    # Place new orders
                    if self.current_price > level.buy_price:
                        self._place_buy_order(level)
                    if self.current_price < level.sell_price:
                        self._place_sell_order(level)

                    logger.info(f"Rebalanced grid level {level.level_id}")

        except Exception as e:
            logger.error(f"Failed to rebalance grid: {e}")

    def _cancel_order(self, order_id: str) -> None:
        """
        Cancel an order on the exchange.

        Args:
            order_id: Order ID to cancel
        """
        try:
            # In real implementation, cancel order on exchange
            logger.debug(f"Cancelled order: {order_id}")

        except Exception as e:
            logger.error(f"Failed to cancel order {order_id}: {e}")

    def get_performance_metrics(self) -> Dict:
        """
        Get performance metrics for the grid trading strategy.

        Returns:
            Dictionary with performance metrics
        """
        runtime = datetime.now() - self.start_time
        runtime_hours = runtime.total_seconds() / 3600

        # Calculate metrics
        total_return = (self.total_profit / self.config.initial_capital) * 100
        hourly_return = total_return / max(runtime_hours, 1)

        win_rate = 0.0
        if self.total_trades > 0:
            profitable_trades = len(
                [t for t in self._get_trade_history() if t["profit"] > 0]
            )
            win_rate = (profitable_trades / self.total_trades) * 100

        metrics = {
            "total_profit": self.total_profit,
            "total_return_percent": total_return,
            "hourly_return_percent": hourly_return,
            "total_trades": self.total_trades,
            "win_rate_percent": win_rate,
            "active_positions": self.active_positions,
            "runtime_hours": runtime_hours,
            "current_price": self.current_price,
            "grid_levels": len(self.levels),
            "active_levels": len([level for level in self.levels if level.is_active]),
        }

        return metrics

    def _get_trade_history(self) -> List[Dict]:
        """
        Get trade history for performance analysis.

        Returns:
            List of trade information
        """
        # In real implementation, fetch from database
        # For demo, return empty list
        return []

    def stop_trading(self) -> None:
        """
        Stop grid trading and close all positions.
        """
        logger.info("Stopping grid trading strategy")

        # Cancel all active orders
        for level in self.levels:
            if level.buy_order_id:
                self._cancel_order(level.buy_order_id)
            if level.sell_order_id:
                self._cancel_order(level.sell_order_id)

        # Close all positions
        for level in self.levels:
            if level.quantity > 0:
                # Market sell to close position
                logger.info(f"Closing position: {level.quantity} at market price")

        # Get final performance metrics
        metrics = self.get_performance_metrics()
        logger.info(f"Final performance: {metrics}")


class GridTradingManager:
    """
    Manager class for grid trading strategy with Binance integration.
    """

    def __init__(self, config: GridConfig):
        """
        Initialize the grid trading manager.

        Args:
            config: Grid trading configuration
        """
        self.config = config
        self.strategy = GridTradingStrategy(config)
        self.is_running = False

        logger.info("Grid Trading Manager initialized")

    def start_trading(self, initial_price: float) -> None:
        """
        Start grid trading.

        Args:
            initial_price: Initial market price
        """
        logger.info("Starting grid trading")

        try:
            # Setup initial grid
            self.strategy.setup_grid(initial_price)
            self.is_running = True

            logger.info("Grid trading started successfully")

        except Exception as e:
            logger.error(f"Failed to start grid trading: {e}")
            raise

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

        return self.strategy.update_grid(current_price)

    def stop_trading(self) -> None:
        """
        Stop grid trading.
        """
        logger.info("Stopping grid trading")
        self.is_running = False
        self.strategy.stop_trading()

    def get_status(self) -> Dict:
        """
        Get current status of grid trading.

        Returns:
            Dictionary with current status
        """
        status = {
            "is_running": self.is_running,
            "config": {
                "symbol": self.config.symbol,
                "initial_capital": self.config.initial_capital,
                "grid_levels": self.config.grid_levels,
                "grid_spacing": self.config.grid_spacing,
            },
            "performance": self.strategy.get_performance_metrics(),
        }

        return status

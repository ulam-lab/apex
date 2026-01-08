"""
Grid Trading Bot for Apex

This module integrates the Grid Trading Strategy with Binance exchange
to create a fully automated trading bot.
"""

import logging
import threading
import time
from datetime import datetime
from typing import Dict, List, Optional

from trading.exchanges.binance_client import BinanceClient, BinanceConfig
from trading.strategies.grid_trading import GridConfig, GridTradingManager

logger = logging.getLogger(__name__)


class GridTradingBot:
    """
    Main Grid Trading Bot that integrates strategy with Binance exchange.

    This bot automatically manages grid trading on Binance, handling
    market data updates, order placement, and performance monitoring.
    """

    def __init__(
        self,
        symbol: str = "BTC/USDT",
        initial_capital: float = 100.0,
        grid_levels: int = 10,
        grid_spacing: float = 0.02,
        api_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        testnet: bool = True,
    ):
        """
        Initialize the Grid Trading Bot.

        Args:
            symbol: Trading symbol (e.g., 'BTC/USDT')
            initial_capital: Initial capital in USDT
            grid_levels: Number of grid levels
            grid_spacing: Grid spacing as percentage
            api_key: Binance API key
            secret_key: Binance secret key
            testnet: Use testnet (True) or live (False)
        """
        self.symbol = symbol
        self.initial_capital = initial_capital
        self.is_running = False
        self.update_interval = 30  # seconds

        # Initialize Binance client
        binance_config = BinanceConfig(
            api_key=api_key, secret_key=secret_key, testnet=testnet, sandbox=testnet
        )
        self.binance_client = BinanceClient(binance_config)

        # Initialize Grid Trading Strategy
        grid_config = GridConfig(
            symbol=symbol,
            initial_capital=initial_capital,
            grid_levels=grid_levels,
            grid_spacing=grid_spacing,
        )
        self.grid_manager = GridTradingManager(grid_config)

        # Performance tracking
        self.start_time = None
        self.total_trades = 0
        self.total_profit = 0.0

        logger.info("=" * 60)
        logger.info("🚀 Grid Trading Bot Initialized")
        logger.info("=" * 60)
        logger.info(f"Symbol: {symbol}")
        logger.info(f"Initial Capital: {initial_capital} USDT")
        logger.info(f"Grid Levels: {grid_levels}")
        logger.info(f"Grid Spacing: {grid_spacing * 100}%")
        logger.info(f"Testnet Mode: {testnet}")
        logger.info("=" * 60)

    def start_trading(self) -> None:
        """
        Start the grid trading bot.
        """
        try:
            logger.info("Starting Grid Trading Bot...")

            # Test Binance connection
            if not self.binance_client.test_connection():
                raise Exception("Failed to connect to Binance")

            # Get current market price
            ticker = self.binance_client.get_ticker(self.symbol)
            current_price = ticker.last_price

            logger.info(f"Current {self.symbol} price: {current_price}")

            # Check account balance
            balance = self.binance_client.get_balance("USDT")
            logger.info(f"Available USDT balance: {balance}")

            if balance < self.initial_capital:
                logger.warning(
                    f"Insufficient balance. Required: {self.initial_capital}, Available: {balance}"
                )

            # Start grid trading
            self.grid_manager.start_trading(current_price)

            # Start monitoring thread
            self.is_running = True
            self.start_time = datetime.now()

            monitoring_thread = threading.Thread(target=self._monitoring_loop)
            monitoring_thread.daemon = True
            monitoring_thread.start()

            logger.info("Grid Trading Bot started successfully!")

        except Exception as e:
            logger.error(f"Failed to start Grid Trading Bot: {e}")
            raise

    def stop_trading(self) -> None:
        """
        Stop the grid trading bot.
        """
        logger.info("Stopping Grid Trading Bot...")

        self.is_running = False

        # Stop grid trading
        self.grid_manager.stop_trading()

        # Get final performance
        try:
            final_status = self.get_status()
            logger.info("=" * 60)
            logger.info("Final Performance Summary")
            logger.info("=" * 60)

            if "error" not in final_status and "grid_trading" in final_status:
                performance = final_status["grid_trading"]["performance"]
                logger.info(f"Total Profit: {performance['total_profit']:.2f} USDT")
                logger.info(f"Total Return: {performance['total_return_percent']:.2f}%")
                logger.info(f"Total Trades: {performance['total_trades']}")
                logger.info(f"Win Rate: {performance['win_rate_percent']:.2f}%")
                logger.info(f"Runtime: {performance['runtime_hours']:.2f} hours")
            else:
                logger.info("Performance data not available")

            logger.info("=" * 60)
        except Exception as e:
            logger.error(f"Failed to get final performance: {e}")

        logger.info("Grid Trading Bot stopped.")

    def _monitoring_loop(self) -> None:
        """
        Main monitoring loop that updates grid trading.
        """
        logger.info("Starting monitoring loop...")

        while self.is_running:
            try:
                # Get current market price
                ticker = self.binance_client.get_ticker(self.symbol)
                current_price = ticker.last_price

                # Update grid trading
                executed_trades = self.grid_manager.update(current_price)

                # Process executed trades
                for trade in executed_trades:
                    self._process_trade(trade)

                # Log status periodically
                if self.total_trades % 10 == 0 and self.total_trades > 0:
                    self._log_status()

                # Wait before next update
                time.sleep(self.update_interval)

            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(5)  # Wait before retrying

    def _process_trade(self, trade: Dict) -> None:
        """
        Process an executed trade.

        Args:
            trade: Trade information
        """
        try:
            trade_type = trade["type"]
            price = trade["price"]
            quantity = trade["quantity"]
            profit = trade["profit"]

            self.total_trades += 1
            self.total_profit += profit

            logger.info(f"✅ {trade_type} trade executed:")
            logger.info(f"   Price: {price:.2f}")
            logger.info(f"   Quantity: {quantity:.6f}")
            logger.info(f"   Profit: {profit:.2f} USDT")
            logger.info(f"   Total Profit: {self.total_profit:.2f} USDT")

        except Exception as e:
            logger.error(f"Failed to process trade: {e}")

    def _log_status(self) -> None:
        """
        Log current status and performance.
        """
        try:
            status = self.get_status()
            performance = status["performance"]

            logger.info("=" * 40)
            logger.info("📊 Grid Trading Status Update")
            logger.info("=" * 40)
            logger.info(f"Current Price: {performance['current_price']:.2f}")
            logger.info(f"Total Profit: {performance['total_profit']:.2f} USDT")
            logger.info(f"Total Return: {performance['total_return_percent']:.2f}%")
            logger.info(f"Total Trades: {performance['total_trades']}")
            logger.info(f"Active Positions: {performance['active_positions']}")
            logger.info(f"Active Grid Levels: {performance['active_levels']}")
            logger.info("=" * 40)

        except Exception as e:
            logger.error(f"Failed to log status: {e}")

    def get_status(self) -> Dict:
        """
        Get current status of the grid trading bot.

        Returns:
            Dictionary with current status
        """
        try:
            # Get grid trading status
            grid_status = self.grid_manager.get_status()

            # Get Binance account info
            account_info = self.binance_client.get_account_info()

            # Get current market data
            ticker = self.binance_client.get_ticker(self.symbol)

            status = {
                "bot_status": {
                    "is_running": self.is_running,
                    "symbol": self.symbol,
                    "initial_capital": self.initial_capital,
                    "start_time": self.start_time.isoformat()
                    if self.start_time
                    else None,
                    "runtime_hours": (datetime.now() - self.start_time).total_seconds()
                    / 3600
                    if self.start_time
                    else 0,
                },
                "market_data": {
                    "current_price": ticker.last_price,
                    "bid": ticker.bid,
                    "ask": ticker.ask,
                    "high_24h": ticker.high_24h,
                    "low_24h": ticker.low_24h,
                    "volume_24h": ticker.volume_24h,
                    "change_24h": ticker.change_24h,
                },
                "account_info": account_info,
                "grid_trading": grid_status,
                "binance_connection": self.binance_client.is_connected,
            }

            return status

        except Exception as e:
            logger.error(f"Failed to get status: {e}")
            return {"error": str(e)}

    def get_performance_summary(self) -> Dict:
        """
        Get detailed performance summary.

        Returns:
            Dictionary with performance metrics
        """
        try:
            status = self.get_status()
            grid_performance = status["grid_trading"]["performance"]

            # Calculate additional metrics
            runtime_hours = grid_performance["runtime_hours"]
            total_return = grid_performance["total_return_percent"]

            # Annualized return (if runtime > 1 hour)
            annualized_return = 0.0
            if runtime_hours > 1:
                annualized_return = (total_return / runtime_hours) * 24 * 365

            # Sharpe ratio (simplified)
            sharpe_ratio = 0.0
            if grid_performance["total_trades"] > 0:
                avg_profit_per_trade = (
                    grid_performance["total_profit"] / grid_performance["total_trades"]
                )
                sharpe_ratio = avg_profit_per_trade / max(
                    grid_performance["total_profit"] * 0.1, 0.01
                )

            performance_summary = {
                "total_profit_usdt": grid_performance["total_profit"],
                "total_return_percent": grid_performance["total_return_percent"],
                "annualized_return_percent": annualized_return,
                "total_trades": grid_performance["total_trades"],
                "win_rate_percent": grid_performance["win_rate_percent"],
                "sharpe_ratio": sharpe_ratio,
                "max_drawdown_percent": 0.0,  # Would need historical data
                "profit_factor": 0.0,  # Would need historical data
                "runtime_hours": runtime_hours,
                "trades_per_hour": grid_performance["total_trades"]
                / max(runtime_hours, 1),
                "profit_per_trade": grid_performance["total_profit"]
                / max(grid_performance["total_trades"], 1),
                "active_positions": grid_performance["active_positions"],
                "grid_efficiency": grid_performance["active_levels"]
                / grid_performance["grid_levels"],
            }

            return performance_summary

        except Exception as e:
            logger.error(f"Failed to get performance summary: {e}")
            return {"error": str(e)}

    def update_config(self, **kwargs) -> None:
        """
        Update bot configuration.

        Args:
            **kwargs: Configuration parameters to update
        """
        try:
            logger.info("Updating bot configuration...")

            # Update grid spacing if provided
            if "grid_spacing" in kwargs:
                new_spacing = kwargs["grid_spacing"]
                logger.info(
                    f"Updating grid spacing from {self.grid_manager.config.grid_spacing} to {new_spacing}"
                )
                # Note: In a real implementation, you'd need to reinitialize the grid

            # Update update interval if provided
            if "update_interval" in kwargs:
                self.update_interval = kwargs["update_interval"]
                logger.info(
                    f"Updated monitoring interval to {self.update_interval} seconds"
                )

            logger.info("Configuration updated successfully")

        except Exception as e:
            logger.error(f"Failed to update configuration: {e}")

    def emergency_stop(self) -> None:
        """
        Emergency stop - immediately stop all trading.
        """
        logger.warning("🚨 EMERGENCY STOP ACTIVATED!")

        try:
            # Stop the bot
            self.stop_trading()

            # Cancel all open orders
            open_orders = self.binance_client.get_open_orders(self.symbol)
            for order in open_orders:
                self.binance_client.cancel_order(order.order_id, order.symbol)
                logger.info(f"Cancelled emergency order: {order.order_id}")

            # Close all positions (market sell)
            positions = self.binance_client.get_positions()
            for position in positions:
                if position["currency"] != "USDT" and position["total"] > 0:
                    try:
                        # Market sell to close position
                        symbol = f"{position['currency']}/USDT"
                        self.binance_client.place_market_order(
                            symbol, "sell", position["total"]
                        )
                        logger.info(
                            f"Emergency closed position: {position['currency']}"
                        )
                    except Exception:
                        logger.warning(
                            f"Failed to close position: {position['currency']}"
                        )

            logger.warning("Emergency stop completed")

        except Exception as e:
            logger.error(f"Error during emergency stop: {e}")


def create_grid_trading_bot(
    symbol: str = "BTC/USDT",
    initial_capital: float = 100.0,
    grid_levels: int = 10,
    grid_spacing: float = 0.02,
    api_key: Optional[str] = None,
    secret_key: Optional[str] = None,
    testnet: bool = True,
) -> GridTradingBot:
    """
    Factory function to create a Grid Trading Bot.

    This function automatically loads configuration from .env file if not provided.

    Args:
        symbol: Trading symbol
        initial_capital: Initial capital in USDT
        grid_levels: Number of grid levels
        grid_spacing: Grid spacing as percentage
        api_key: Binance API key (if None, loads from .env)
        secret_key: Binance secret key (if None, loads from .env)
        testnet: Use testnet (True) or live (False)

    Returns:
        Configured Grid Trading Bot
    """
    # Import here to avoid circular imports
    from config import get_binance_keys, get_config, validate_binance_config

    # Load configuration from .env if not provided
    if api_key is None or secret_key is None:
        try:
            config = get_config()
            env_api_key, env_secret_key = get_binance_keys(use_testnet=testnet)

            if api_key is None:
                api_key = env_api_key
            if secret_key is None:
                secret_key = env_secret_key

            # Validate configuration
            if not validate_binance_config(use_testnet=testnet):
                logger.warning("Binance API keys not properly configured in .env file")
                logger.info("Running in demo mode with simulated data")
                # Continue with None keys for demo mode
        except Exception as e:
            logger.warning(f"Failed to load configuration from .env: {e}")
            logger.info("Running in demo mode with simulated data")

    return GridTradingBot(
        symbol=symbol,
        initial_capital=initial_capital,
        grid_levels=grid_levels,
        grid_spacing=grid_spacing,
        api_key=api_key,
        secret_key=secret_key,
        testnet=testnet,
    )

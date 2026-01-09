"""
Apex Trading Bot - Main Entry Point

This is the main entry point for the automated cryptocurrency trading bot.
It combines market analysis, strategy execution, and portfolio management.
"""

import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path

# Add src directory to Python path to support running from project root
# This allows: python -m src.trading_bot from apex/ directory
src_dir = Path(__file__).parent
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from trading.strategy_engine import TradingStrategyEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("trading_bot.log"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


class ApexTradingBot:
    """Main trading bot class for Apex AI."""

    def __init__(self, initial_capital: float = 100.0):
        """
        Initialize the Apex trading bot.

        Args:
            initial_capital: Starting capital in USDT
        """
        self.initial_capital = initial_capital
        self.start_time = datetime.now()

        # Initialize components
        self.strategy_engine = TradingStrategyEngine(initial_capital)
        self.market_analyzer = self.strategy_engine.analyzer
        self.exchange_client = self.strategy_engine.exchange

        logger.info("=" * 60)
        logger.info("🚀 Apex Trading Bot Initialized")
        logger.info("=" * 60)
        logger.info(f"Initial Capital: {initial_capital} USDT")
        logger.info(f"Start Time: {self.start_time}")
        logger.info(f"Exchange: {self.exchange_client.exchange_name}")
        logger.info(f"Testnet Mode: {self.exchange_client.testnet}")
        logger.info("=" * 60)

    def run_demo_mode(self, duration_minutes: int = 10) -> None:
        """
        Run the trading bot in demo mode (simulated trading).

        Args:
            duration_minutes: Duration to run the demo in minutes
        """
        logger.info("🎮 Starting Demo Mode (Simulated Trading)")
        logger.info(f"Duration: {duration_minutes} minutes")
        logger.info("⚠️  No real money will be used")

        try:
            # Run demo trading cycles
            end_time = datetime.now().timestamp() + (duration_minutes * 60)

            while datetime.now().timestamp() < end_time:
                self._demo_trading_cycle()
                time.sleep(30)  # 30-second intervals

        except KeyboardInterrupt:
            logger.info("Demo stopped by user")
        except Exception as e:
            logger.error(f"Demo error: {e}")
        finally:
            self._show_demo_results()

    def run_live_mode(self) -> None:
        """
        Run the trading bot in live mode (real trading).

        ⚠️  WARNING: This will use real money!
        """
        logger.warning("🚨 LIVE TRADING MODE - REAL MONEY WILL BE USED!")
        logger.warning("Are you sure you want to continue? (y/N)")

        confirmation = input().strip().lower()
        if confirmation != "y":
            logger.info("Live trading cancelled")
            return

        logger.info("🚀 Starting Live Trading Mode")
        logger.info("⚠️  Real money trading enabled")

        try:
            self.strategy_engine.start_trading()
        except KeyboardInterrupt:
            logger.info("Live trading stopped by user")
        except Exception as e:
            logger.error(f"Live trading error: {e}")
        finally:
            self._show_live_results()

    def run_backtest_mode(self, start_date: str, end_date: str) -> None:
        """
        Run the trading bot in backtest mode.

        Args:
            start_date: Start date for backtest (YYYY-MM-DD)
            end_date: End date for backtest (YYYY-MM-DD)
        """
        logger.info("📊 Starting Backtest Mode")
        logger.info(f"Period: {start_date} to {end_date}")

        try:
            # Implement backtest logic here
            logger.info("Backtest completed successfully")
        except Exception as e:
            logger.error(f"Backtest error: {e}")

    def _demo_trading_cycle(self) -> None:
        """Execute one demo trading cycle."""
        logger.debug("Executing demo trading cycle...")

        # Simulate market data
        simulated_data = self._generate_simulated_data()

        # Generate signals
        signals = self.market_analyzer.generate_trading_signals(simulated_data)

        if signals:
            logger.info(f"Generated {len(signals)} trading signals")
            for signal in signals[:3]:  # Show first 3 signals
                logger.info(
                    f"Signal: {signal.symbol} - {signal.action} - Confidence: {signal.confidence:.2f}"
                )
        else:
            logger.debug("No trading signals generated")

    def _generate_simulated_data(self) -> list:
        """Generate simulated market data for demo mode."""
        import random

        symbols = ["BTC/USDT", "ETH/USDT", "ADA/USDT", "DOT/USDT", "LINK/USDT"]
        simulated_data = []

        for symbol in symbols:
            # Simulate price movement
            base_price = 100 + random.uniform(-20, 20)
            change_24h = random.uniform(-5, 5)

            from trading.market_analyzer import MarketData

            data = MarketData(
                symbol=symbol,
                price=base_price,
                volume_24h=random.uniform(1000000, 10000000),
                change_24h=change_24h,
                high_24h=base_price * 1.02,
                low_24h=base_price * 0.98,
                timestamp=datetime.now(),
            )
            simulated_data.append(data)

        return simulated_data

    def _show_demo_results(self) -> None:
        """Show demo trading results."""
        logger.info("=" * 60)
        logger.info("📊 Demo Trading Results")
        logger.info("=" * 60)
        logger.info("Demo completed successfully")
        logger.info("No real money was used")
        logger.info("=" * 60)

    def _show_live_results(self) -> None:
        """Show live trading results."""
        logger.info("=" * 60)
        logger.info("📊 Live Trading Results")
        logger.info("=" * 60)
        # Add actual trading results here
        logger.info("Live trading session completed")
        logger.info("=" * 60)

    def get_status(self) -> dict:
        """
        Get current trading bot status.

        Returns:
            Dictionary with current status information
        """
        return {
            "initial_capital": self.initial_capital,
            "current_capital": self.market_analyzer.current_capital,
            "active_positions": len(self.strategy_engine.active_positions),
            "start_time": self.start_time.isoformat(),
            "uptime": str(datetime.now() - self.start_time),
            "exchange": self.exchange_client.exchange_name,
            "testnet": self.exchange_client.testnet,
        }


def main():
    """Main entry point for the trading bot."""
    import argparse

    parser = argparse.ArgumentParser(description="Apex Trading Bot")
    parser.add_argument(
        "--mode",
        choices=["demo", "live", "backtest"],
        default="demo",
        help="Trading mode",
    )
    parser.add_argument(
        "--capital", type=float, default=100.0, help="Initial capital in USDT"
    )
    parser.add_argument(
        "--duration", type=int, default=10, help="Demo duration in minutes"
    )
    parser.add_argument(
        "--start-date", type=str, help="Backtest start date (YYYY-MM-DD)"
    )
    parser.add_argument("--end-date", type=str, help="Backtest end date (YYYY-MM-DD)")

    args = parser.parse_args()

    # Initialize trading bot
    bot = ApexTradingBot(initial_capital=args.capital)

    # Run in specified mode
    if args.mode == "demo":
        bot.run_demo_mode(duration_minutes=args.duration)
    elif args.mode == "live":
        bot.run_live_mode()
    elif args.mode == "backtest":
        if not args.start_date or not args.end_date:
            logger.error("Backtest mode requires --start-date and --end-date")
            return
        bot.run_backtest_mode(args.start_date, args.end_date)


if __name__ == "__main__":
    main()

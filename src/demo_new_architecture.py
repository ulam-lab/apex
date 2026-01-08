#!/usr/bin/env python3
"""
Demo of new exchange architecture with Adapter/Facade pattern.
"""

import logging
import sys
import time
from datetime import datetime
from typing import Optional

# Add src to path
sys.path.append("src")

from config import get_binance_keys
from trading.exchanges.base_exchange import ExchangeFacade
from trading.exchanges.exchange_factory import ExchangeType, create_binance_exchange

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class NewArchitectureDemo:
    """Demo of new exchange architecture."""

    def __init__(self):
        """Initialize demo."""
        self.exchange: Optional[ExchangeFacade] = None
        self.is_running = False

    def initialize_exchange(self, testnet: bool = True) -> None:
        """
        Initialize exchange with new architecture.

        Args:
            testnet: Use testnet
        """
        try:
            logger.info("=" * 60)
            logger.info("🏗️ New Exchange Architecture Demo")
            logger.info("=" * 60)

            # Get API keys (uses config from .env if testnet=None)
            api_key, secret_key = get_binance_keys(use_testnet=None)

            # Create exchange using new architecture
            self.exchange = create_binance_exchange(
                api_key=api_key,
                secret_key=secret_key,
                testnet=None,  # Use config from .env
                futures=True,
            )

            logger.info("✅ Exchange initialized with new architecture!")
            logger.info(f"📊 Testnet: {testnet}")
            logger.info("🚀 Futures: True")

        except Exception as e:
            logger.error(f"Failed to initialize exchange: {e}")
            raise

    def test_basic_operations(self) -> None:
        """Test basic exchange operations."""
        try:
            logger.info("\n" + "=" * 60)
            logger.info("🧪 Testing Basic Operations")
            logger.info("=" * 60)

            # Test connection
            logger.info("🔗 Testing connection...")
            if self.exchange.adapter.is_connected:
                logger.info("✅ Connection successful!")
            else:
                logger.error("❌ Connection failed!")
                return

            # Test getting markets
            logger.info("\n📊 Getting available markets...")
            markets = self.exchange.adapter.get_markets()
            logger.info(f"Found {len(markets)} markets")

            # Show sample markets
            logger.info("Sample markets:")
            for market in markets[:10]:
                logger.info(f"  {market}")

            # Test getting ticker
            if markets:
                test_symbol = markets[0]
                logger.info(f"\n📈 Testing ticker for {test_symbol}...")
                ticker = self.exchange.get_current_price(test_symbol)
                logger.info(f"Current price: {ticker}")

            # Test getting balance
            logger.info("\n💰 Testing balance...")
            try:
                balance = self.exchange.get_account_balance("USDT")
                logger.info(f"USDT Balance: {balance}")
            except Exception as e:
                logger.warning(f"Could not get balance (may need API permissions): {e}")

            # Test getting fees
            if markets:
                logger.info(f"\n💸 Testing fees for {test_symbol}...")
                fees = self.exchange.adapter.get_fees(test_symbol)
                logger.info(f"Maker fee: {fees.maker_fee:.4f}%")
                logger.info(f"Taker fee: {fees.taker_fee:.4f}%")

        except Exception as e:
            logger.error(f"Basic operations test failed: {e}")

    def test_futures_operations(self) -> None:
        """Test futures-specific operations."""
        try:
            logger.info("\n" + "=" * 60)
            logger.info("🚀 Testing Futures Operations")
            logger.info("=" * 60)

            if not self.exchange.adapter.is_futures_supported():
                logger.warning("❌ Futures not supported by this exchange")
                return

            # Test getting positions
            logger.info("📊 Getting positions...")
            positions = self.exchange.adapter.get_positions()
            logger.info(f"Found {len(positions)} positions")

            for position in positions[:5]:  # Show first 5
                logger.info(
                    f"  {position.symbol}: {position.side} {position.size} @ {position.entry_price}"
                )

            # Test getting open orders
            logger.info("\n📋 Getting open orders...")
            orders = self.exchange.get_open_orders()
            logger.info(f"Found {len(orders)} open orders")

            for order in orders[:5]:  # Show first 5
                logger.info(
                    f"  {order.symbol}: {order.side} {order.amount} @ {order.price}"
                )

        except Exception as e:
            logger.error(f"Futures operations test failed: {e}")

    def test_facade_operations(self) -> None:
        """Test facade pattern operations."""
        try:
            logger.info("\n" + "=" * 60)
            logger.info("🎭 Testing Facade Pattern")
            logger.info("=" * 60)

            # Test facade convenience methods
            if self.exchange.adapter.get_markets():
                test_symbol = self.exchange.adapter.get_markets()[0]

                logger.info(f"Testing facade methods for {test_symbol}...")

                # Get current price via facade
                price = self.exchange.get_current_price(test_symbol)
                logger.info(f"Current price (facade): {price}")

                # Get position size via facade
                position_size = self.exchange.get_position_size(test_symbol)
                logger.info(f"Position size (facade): {position_size}")

                # Get unrealized PnL via facade
                pnl = self.exchange.get_unrealized_pnl(test_symbol)
                logger.info(f"Unrealized PnL (facade): {pnl}")

            # Test balance methods
            try:
                free_balance = self.exchange.get_account_balance("USDT")
                total_balance = self.exchange.get_total_balance("USDT")
                logger.info(f"USDT Free Balance (facade): {free_balance}")
                logger.info(f"USDT Total Balance (facade): {total_balance}")
            except Exception as e:
                logger.warning(f"Could not get balance via facade: {e}")

        except Exception as e:
            logger.error(f"Facade operations test failed: {e}")

    def run_demo(self, testnet: bool = True) -> None:
        """
        Run the complete demo.

        Args:
            testnet: Use testnet
        """
        try:
            # Initialize exchange
            self.initialize_exchange(testnet)

            # Test basic operations
            self.test_basic_operations()

            # Test futures operations
            self.test_futures_operations()

            # Test facade operations
            self.test_facade_operations()

            logger.info("\n" + "=" * 60)
            logger.info("✅ New Architecture Demo Complete!")
            logger.info("=" * 60)

            logger.info("\n🎯 Architecture Benefits:")
            logger.info("✅ Clean separation of concerns")
            logger.info("✅ Easy to add new exchanges")
            logger.info("✅ Direct API control")
            logger.info("✅ Simplified interface via Facade")
            logger.info("✅ Better error handling")
            logger.info("✅ Support for USDC futures (when available)")

        except Exception as e:
            logger.error(f"Demo failed: {e}")
            raise


def main():
    """Main function."""
    try:
        demo = NewArchitectureDemo()
        demo.run_demo(testnet=True)  # Use testnet for safety

    except Exception as e:
        logger.error(f"Failed to run demo: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

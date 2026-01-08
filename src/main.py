"""
Main module for the Apex project.

This module contains the core functionality of the application.
"""

import logging
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def hello_world(name: Optional[str] = None) -> str:
    """
    Return a greeting message.

    Args:
        name: Optional name to include in the greeting. If None, uses "World".

    Returns:
        A greeting string.

    Examples:
        >>> hello_world()
        'Hello, World!'
        >>> hello_world("Alice")
        'Hello, Alice!'
    """
    if name is None:
        name = "World"

    message = f"Hello, {name}!"
    logger.info(f"Generated greeting: {message}")
    return message


def calculate_fibonacci(n: int) -> int:
    """
    Calculate the nth Fibonacci number.

    Args:
        n: The position in the Fibonacci sequence (0-based).

    Returns:
        The nth Fibonacci number.

    Raises:
        ValueError: If n is negative.

    Examples:
        >>> calculate_fibonacci(0)
        0
        >>> calculate_fibonacci(1)
        1
        >>> calculate_fibonacci(10)
        55
    """
    if n < 0:
        raise ValueError("n must be non-negative")

    if n <= 1:
        return n

    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b

    logger.info(f"Calculated Fibonacci({n}) = {b}")
    return b


def start_trading_bot() -> None:
    """
    Start the Apex trading bot.

    This function initializes and runs the automated cryptocurrency trading bot.
    """
    try:
        from trading_bot import ApexTradingBot

        logger.info("🚀 Starting Apex Trading Bot...")
        bot = ApexTradingBot(initial_capital=100.0)

        # Run in demo mode for safety
        logger.info("🎮 Running in Demo Mode (simulated trading)")
        bot.run_demo_mode()

    except ImportError as e:
        logger.error(f"Failed to import trading bot: {e}")
        logger.info("Please ensure all trading dependencies are installed")
    except Exception as e:
        logger.error(f"Trading bot error: {e}")


def show_trading_status() -> dict:
    """
    Show the current status of the trading system.

    Returns:
        Dictionary with trading system status
    """
    try:
        from trading.strategy_engine import TradingStrategyEngine

        engine = TradingStrategyEngine(initial_capital=100.0)
        status = engine.get_strategy_performance()

        logger.info("📊 Trading System Status:")
        logger.info(f"  Exchange: {status['exchange_info']['name']}")
        logger.info(f"  Testnet Mode: {status['exchange_info']['testnet']}")
        logger.info(
            f"  Initial Capital: {status['portfolio']['initial_capital']:.2f} USDT"
        )
        logger.info(
            f"  Current Capital: {status['portfolio']['current_capital']:.2f} USDT"
        )
        logger.info(f"  Total Return: {status['portfolio']['total_return']:.2f}%")
        logger.info(f"  Active Positions: {len(status['active_positions'])}")

        return status

    except ImportError as e:
        logger.error(f"Failed to import trading system: {e}")
        return {"error": "Trading system not available"}


def main() -> None:
    """Main entry point for the application."""
    logger.info("Starting Apex application")

    # Example usage of core functions
    print(hello_world())
    print(hello_world("Apex"))

    # Calculate some Fibonacci numbers
    for i in range(10):
        result = calculate_fibonacci(i)
        print(f"Fibonacci({i}) = {result}")

    # Show trading system status
    print("\n" + "=" * 60)
    print("🤖 Apex Trading System")
    print("=" * 60)
    show_trading_status()

    # Ask user if they want to start trading
    print("\nOptions:")
    print("1. Start Trading Bot (Demo Mode)")
    print("2. Exit")

    choice = input("Select option (1-2): ").strip()

    if choice == "1":
        start_trading_bot()
    else:
        logger.info("Apex application completed")


if __name__ == "__main__":
    main()

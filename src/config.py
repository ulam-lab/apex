"""
Configuration management for Apex Trading Bot.

This module handles loading configuration from environment variables
and .env files, providing a centralized configuration interface.
"""

import logging
import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

logger = logging.getLogger(__name__)


@dataclass
class BinanceConfig:
    """Binance API configuration."""

    api_key: Optional[str] = None
    secret_key: Optional[str] = None
    testnet_api_key: Optional[str] = None
    testnet_secret_key: Optional[str] = None
    use_testnet: bool = True
    leverage: int = 1  # Default leverage for futures
    margin_mode: str = "cross"  # Default margin mode for futures


@dataclass
class TradingConfig:
    """Trading configuration."""

    symbol: str = "BTC/USDT"
    initial_capital: float = 100.0
    grid_levels: int = 10
    grid_spacing: float = 0.02


@dataclass
class DemoConfig:
    """Demo configuration."""

    duration_minutes: int = 30
    demo_mode: bool = True


@dataclass
class LoggingConfig:
    """Logging configuration."""

    level: str = "INFO"
    file: str = "trading_bot.log"


@dataclass
class AppConfig:
    """Main application configuration."""

    binance: BinanceConfig
    trading: TradingConfig
    demo: DemoConfig
    logging: LoggingConfig


class ConfigManager:
    """Configuration manager for loading and managing app settings."""

    def __init__(self, env_file: str = None):
        """
        Initialize configuration manager.

        Args:
            env_file: Path to .env file
        """
        if env_file is None:
            # Szukaj .env w katalogu głównym projektu niezależnie od miejsca uruchomienia
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            env_file = os.path.join(project_root, ".env")
        self.env_file = env_file
        self.config = None

        # Load environment variables
        self._load_env()

        # Load configuration
        self.config = self._load_config()

        logger.info("Configuration loaded successfully")

    def _load_env(self) -> None:
        """Load environment variables from .env file."""
        try:
            # Try to load .env file
            if os.path.exists(self.env_file):
                load_dotenv(self.env_file)
                logger.info(f"Loaded environment variables from {self.env_file}")
            else:
                logger.warning(
                    f"Environment file {self.env_file} not found. Using system environment variables."
                )
        except Exception as e:
            logger.error(f"Failed to load environment file: {e}")

    def _load_config(self) -> AppConfig:
        """Load configuration from environment variables."""

        # Binance configuration
        binance_config = BinanceConfig(
            api_key=os.getenv("BINANCE_API_KEY"),
            secret_key=os.getenv("BINANCE_SECRET_KEY"),
            testnet_api_key=os.getenv("BINANCE_TESTNET_API_KEY"),
            testnet_secret_key=os.getenv("BINANCE_TESTNET_SECRET_KEY"),
            use_testnet=self._parse_bool(os.getenv("USE_TESTNET", "true")),
            leverage=int(os.getenv("LEVERAGE", "1")),
            margin_mode=os.getenv("MARGIN_MODE", "cross"),
        )

        # Trading configuration
        trading_config = TradingConfig(
            symbol=os.getenv("TRADING_SYMBOL", "BTC/USDT"),
            initial_capital=float(os.getenv("INITIAL_CAPITAL", "100.0")),
            grid_levels=int(os.getenv("GRID_LEVELS", "10")),
            grid_spacing=float(os.getenv("GRID_SPACING", "0.02")),
        )

        # Demo configuration
        demo_config = DemoConfig(
            duration_minutes=int(os.getenv("DEMO_DURATION_MINUTES", "30")),
            demo_mode=self._parse_bool(os.getenv("DEMO_MODE", "true")),
        )

        # Logging configuration
        logging_config = LoggingConfig(
            level=os.getenv("LOG_LEVEL", "INFO"),
            file=os.getenv("LOG_FILE", "trading_bot.log"),
        )

        return AppConfig(
            binance=binance_config,
            trading=trading_config,
            demo=demo_config,
            logging=logging_config,
        )

    def _parse_bool(self, value: str) -> bool:
        """Parse boolean value from string."""
        if value is None:
            return False
        return value.lower() in ("true", "1", "yes", "on")

    def get_binance_keys(
        self, use_testnet: Optional[bool] = None
    ) -> tuple[Optional[str], Optional[str]]:
        """
        Get Binance API keys.

        Args:
            use_testnet: Whether to use testnet keys. If None, uses config from .env

        Returns:
            Tuple of (api_key, secret_key)
        """
        # Use config from .env if use_testnet is None
        if use_testnet is None:
            use_testnet = self.config.binance.use_testnet

        if use_testnet:
            return (
                self.config.binance.testnet_api_key,
                self.config.binance.testnet_secret_key,
            )
        else:
            return self.config.binance.api_key, self.config.binance.secret_key

    def validate_binance_config(self, use_testnet: Optional[bool] = None) -> bool:
        """
        Validate Binance configuration.

        Args:
            use_testnet: Whether to validate testnet keys. If None, uses config from .env

        Returns:
            True if configuration is valid
        """
        api_key, secret_key = self.get_binance_keys(use_testnet)

        if not api_key or not secret_key:
            logger.warning(
                f"Binance {'testnet' if use_testnet else 'mainnet'} API keys not configured"
            )
            return False

        # Basic validation - check if keys are not placeholder values
        if (
            api_key == "your_binance_api_key_here"
            or secret_key == "your_binance_secret_key_here"
        ):
            logger.warning(
                f"Binance {'testnet' if use_testnet else 'mainnet'} API keys are placeholder values"
            )
            return False

        return True

    def get_config(self) -> AppConfig:
        """Get the complete application configuration."""
        return self.config

    def update_config(self, **kwargs) -> None:
        """
        Update configuration values.

        Args:
            **kwargs: Configuration updates
        """
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
                logger.info(f"Updated configuration: {key} = {value}")


# Global configuration instance
_config_manager = None


def get_config_manager() -> ConfigManager:
    """Get the global configuration manager instance."""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def get_config() -> AppConfig:
    """Get the application configuration."""
    return get_config_manager().get_config()


def get_binance_keys(
    use_testnet: Optional[bool] = None,
) -> tuple[Optional[str], Optional[str]]:
    """Get Binance API keys."""
    return get_config_manager().get_binance_keys(use_testnet)


def validate_binance_config(use_testnet: Optional[bool] = None) -> bool:
    """Validate Binance configuration."""
    return get_config_manager().validate_binance_config(use_testnet)

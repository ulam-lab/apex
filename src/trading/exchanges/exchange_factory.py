"""
Exchange factory for creating exchange adapters.
"""

from enum import Enum
from typing import Any, Dict, Optional

from .base_exchange import ExchangeAdapter, ExchangeFacade
from .binance_client import BinanceClient, BinanceConfig


class ExchangeType(Enum):
    """Supported exchange types."""

    BINANCE_API = "binance_api"
    BINANCE_CCXT = "binance_ccxt"
    BYBIT = "bybit"
    OKX = "okx"
    GATE = "gate"


class ExchangeFactory:
    """
    Factory for creating exchange adapters.
    """

    @staticmethod
    def create_exchange(
        exchange_type: ExchangeType, config: Dict[str, Any]
    ) -> ExchangeAdapter:
        """
        Create exchange adapter.

        Args:
            exchange_type: Type of exchange
            config: Exchange configuration

        Returns:
            Exchange adapter instance
        """
        if exchange_type == ExchangeType.BINANCE_API:
            return BinanceFactory.create_binance_api(config)
        else:
            raise ValueError(f"Unsupported exchange type: {exchange_type}")

    @staticmethod
    def create_exchange_facade(
        exchange_type: ExchangeType, config: Dict[str, Any]
    ) -> ExchangeFacade:
        """
        Create exchange facade.

        Args:
            exchange_type: Type of exchange
            config: Exchange configuration

        Returns:
            Exchange facade instance
        """
        adapter = ExchangeFactory.create_exchange(exchange_type, config)
        return ExchangeFacade(adapter)


class BinanceFactory:
    """
    Factory for creating Binance exchange adapters.
    """

    @staticmethod
    def create_binance_api(config: Dict[str, Any]) -> BinanceClient:
        """
        Create Binance API adapter.

        Args:
            config: Configuration dictionary

        Returns:
            Binance API adapter
        """
        # If testnet is None, try to get from config, otherwise default to True
        testnet = config.get("testnet")
        if testnet is None:
            # Try to get from environment config
            from config import get_config

            try:
                app_config = get_config()
                testnet = app_config.binance.use_testnet
            except Exception:
                testnet = True  # Default fallback

        binance_config = BinanceConfig(
            api_key=config.get("api_key"),
            secret_key=config.get("secret_key"),
            testnet=testnet,
            futures=config.get("futures", True),
        )

        return BinanceClient(binance_config)


class ExchangeConfigBuilder:
    """
    Builder for exchange configurations.
    """

    def __init__(self):
        """Initialize configuration builder."""
        self.config = {}

    def with_api_keys(self, api_key: str, secret_key: str) -> "ExchangeConfigBuilder":
        """Add API keys."""
        self.config["api_key"] = api_key
        self.config["secret_key"] = secret_key
        return self

    def with_testnet(self, testnet: bool = True) -> "ExchangeConfigBuilder":
        """Set testnet flag."""
        self.config["testnet"] = testnet
        return self

    def with_futures(self, futures: bool = True) -> "ExchangeConfigBuilder":
        """Set futures flag."""
        self.config["futures"] = futures
        return self

    def with_leverage(self, leverage: int) -> "ExchangeConfigBuilder":
        """Set leverage."""
        self.config["leverage"] = leverage
        return self

    def with_margin_mode(self, margin_mode: str) -> "ExchangeConfigBuilder":
        """Set margin mode."""
        self.config["margin_mode"] = margin_mode
        return self

    def build(self) -> Dict[str, Any]:
        """Build configuration dictionary."""
        return self.config.copy()


# Convenience functions
def create_binance_exchange(
    api_key: Optional[str] = None,
    secret_key: Optional[str] = None,
    testnet: Optional[bool] = True,
    futures: bool = True,
) -> ExchangeFacade:
    """
    Create Binance exchange facade.

    Args:
        api_key: API key
        secret_key: Secret key
        testnet: Use testnet
        futures: Use futures trading

    Returns:
        Exchange facade
    """
    config = (
        ExchangeConfigBuilder()
        .with_api_keys(api_key or "", secret_key or "")
        .with_testnet(testnet)
        .with_futures(futures)
        .build()
    )

    return ExchangeFactory.create_exchange_facade(ExchangeType.BINANCE_API, config)


def create_binance_api_adapter(
    api_key: Optional[str] = None,
    secret_key: Optional[str] = None,
    testnet: Optional[bool] = True,
    futures: bool = True,
) -> BinanceClient:
    """
    Create Binance API adapter.

    Args:
        api_key: API key
        secret_key: Secret key
        testnet: Use testnet
        futures: Use futures trading

    Returns:
        Binance API adapter
    """
    config = (
        ExchangeConfigBuilder()
        .with_api_keys(api_key or "", secret_key or "")
        .with_testnet(testnet)
        .with_futures(futures)
        .build()
    )

    return BinanceFactory.create_binance_api(config)

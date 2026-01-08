"""
Exchange Clients Module for Apex

This module contains exchange client implementations including:
 - Binance API Adapter
 - Future exchange clients (Coinbase, Kraken, etc.)
"""

from .base_exchange import ExchangeFacade
from .binance_client import BinanceClient, BinanceConfig, OrderInfo, TickerInfo
from .exchange_factory import ExchangeType, create_binance_exchange

__all__ = [
    "BinanceClient",
    "BinanceConfig",
    "OrderInfo",
    "TickerInfo",
    "ExchangeFacade",
    "create_binance_exchange",
    "ExchangeType",
]

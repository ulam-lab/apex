"""
Base exchange interface and adapter pattern implementation.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class TickerInfo:
    """Ticker information."""

    symbol: str
    last_price: float
    bid: float
    ask: float
    high_24h: float
    low_24h: float
    volume_24h: float
    change_24h: float
    timestamp: datetime


@dataclass
class OrderInfo:
    """Order information."""

    order_id: str
    symbol: str
    side: str  # 'buy' or 'sell'
    type: str  # 'market', 'limit', etc.
    amount: float
    price: Optional[float] = None
    status: str = "open"
    filled: float = 0.0
    remaining: float = 0.0
    cost: float = 0.0
    timestamp: Optional[datetime] = None


@dataclass
class PositionInfo:
    """Position information."""

    symbol: str
    side: str  # 'long' or 'short'
    size: float
    entry_price: float
    mark_price: float
    unrealized_pnl: float
    margin_type: str
    leverage: int
    liquidation_price: float
    timestamp: datetime


@dataclass
class BalanceInfo:
    """Balance information."""

    currency: str
    free: float
    used: float
    total: float
    timestamp: datetime


@dataclass
class FeeInfo:
    """Fee information."""

    symbol: str
    maker_fee: float
    taker_fee: float
    info: Dict[str, Any]


class ExchangeAdapter(ABC):
    """
    Abstract base class for exchange adapters.

    Implements Adapter Pattern for unified exchange interface.
    """

    def __init__(self, config):
        """
        Initialize exchange adapter.

        Args:
            config: Exchange configuration (object or dict)
        """
        self.config = config
        self.is_connected = False
        self._initialize()

    @abstractmethod
    def _initialize(self) -> None:
        """Initialize the exchange connection."""
        pass

    @abstractmethod
    def connect(self) -> bool:
        """
        Connect to the exchange.

        Returns:
            True if successful
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Disconnect from the exchange."""
        pass

    @abstractmethod
    def get_ticker(self, symbol: str) -> TickerInfo:
        """
        Get current ticker information.

        Args:
            symbol: Trading symbol

        Returns:
            Ticker information
        """
        pass

    @abstractmethod
    def get_balance(self, currency: str) -> BalanceInfo:
        """
        Get account balance.

        Args:
            currency: Currency symbol

        Returns:
            Balance information
        """
        pass

    @abstractmethod
    def place_order(
        self,
        symbol: str,
        side: str,
        amount: float,
        price: Optional[float] = None,
        order_type: str = "limit",
    ) -> OrderInfo:
        """
        Place an order.

        Args:
            symbol: Trading symbol
            side: 'buy' or 'sell'
            amount: Order amount
            price: Order price (for limit orders)
            order_type: 'market' or 'limit'

        Returns:
            Order information
        """
        pass

    @abstractmethod
    def cancel_order(self, order_id: str, symbol: str) -> bool:
        """
        Cancel an order.

        Args:
            order_id: Order ID
            symbol: Trading symbol

        Returns:
            True if successful
        """
        pass

    @abstractmethod
    def get_orders(self, symbol: Optional[str] = None) -> List[OrderInfo]:
        """
        Get open orders.

        Args:
            symbol: Optional symbol filter

        Returns:
            List of orders
        """
        pass

    @abstractmethod
    def get_positions(self, symbol: Optional[str] = None) -> List[PositionInfo]:
        """
        Get current positions (for futures).

        Args:
            symbol: Optional symbol filter

        Returns:
            List of positions
        """
        pass

    @abstractmethod
    def get_fees(self, symbol: str) -> FeeInfo:
        """
        Get trading fees.

        Args:
            symbol: Trading symbol

        Returns:
            Fee information
        """
        pass

    @abstractmethod
    def get_markets(self) -> List[str]:
        """
        Get available markets.

        Returns:
            List of market symbols
        """
        pass

    def is_futures_supported(self) -> bool:
        """
        Check if futures trading is supported.

        Returns:
            True if futures supported
        """
        return False

    def is_spot_supported(self) -> bool:
        """
        Check if spot trading is supported.

        Returns:
            True if spot supported
        """
        return True


class ExchangeFacade:
    """
    Facade pattern for exchange operations.

    Provides simplified interface for trading operations.
    """

    def __init__(self, exchange_adapter: ExchangeAdapter):
        """
        Initialize exchange facade.

        Args:
            exchange_adapter: Exchange adapter instance
        """
        self.adapter = exchange_adapter

    def get_current_price(self, symbol: str) -> float:
        """
        Get current price for a symbol.

        Args:
            symbol: Trading symbol

        Returns:
            Current price
        """
        ticker = self.adapter.get_ticker(symbol)
        return ticker.last_price

    def place_market_buy(self, symbol: str, amount: float) -> OrderInfo:
        """
        Place a market buy order.

        Args:
            symbol: Trading symbol
            amount: Order amount

        Returns:
            Order information
        """
        return self.adapter.place_order(symbol, "buy", amount, order_type="market")

    def place_market_sell(self, symbol: str, amount: float) -> OrderInfo:
        """
        Place a market sell order.

        Args:
            symbol: Trading symbol
            amount: Order amount

        Returns:
            Order information
        """
        return self.adapter.place_order(symbol, "sell", amount, order_type="market")

    def place_limit_buy(self, symbol: str, amount: float, price: float) -> OrderInfo:
        """
        Place a limit buy order.

        Args:
            symbol: Trading symbol
            amount: Order amount
            price: Order price

        Returns:
            Order information
        """
        return self.adapter.place_order(symbol, "buy", amount, price, "limit")

    def place_limit_sell(self, symbol: str, amount: float, price: float) -> OrderInfo:
        """
        Place a limit sell order.

        Args:
            symbol: Trading symbol
            amount: Order amount
            price: Order price

        Returns:
            Order information
        """
        return self.adapter.place_order(symbol, "sell", amount, price, "limit")

    def get_account_balance(self, currency: str = "USDT") -> float:
        """
        Get account balance for a currency.

        Args:
            currency: Currency symbol

        Returns:
            Available balance
        """
        balance = self.adapter.get_balance(currency)
        return balance.free

    def get_total_balance(self, currency: str = "USDT") -> float:
        """
        Get total balance for a currency.

        Args:
            currency: Currency symbol

        Returns:
            Total balance
        """
        balance = self.adapter.get_balance(currency)
        return balance.total

    def get_open_orders(self, symbol: Optional[str] = None) -> List[OrderInfo]:
        """
        Get open orders.

        Args:
            symbol: Optional symbol filter

        Returns:
            List of open orders
        """
        return self.adapter.get_orders(symbol)

    def cancel_all_orders(self, symbol: Optional[str] = None) -> bool:
        """
        Cancel all open orders.

        Args:
            symbol: Optional symbol filter

        Returns:
            True if successful
        """
        orders = self.get_open_orders(symbol)
        success = True

        for order in orders:
            if not self.adapter.cancel_order(order.order_id, order.symbol):
                success = False

        return success

    def get_position_size(self, symbol: str) -> float:
        """
        Get current position size for a symbol.

        Args:
            symbol: Trading symbol

        Returns:
            Position size (positive for long, negative for short)
        """
        if not self.adapter.is_futures_supported():
            return 0.0

        positions = self.adapter.get_positions(symbol)
        total_size = 0.0

        for position in positions:
            if position.side == "long":
                total_size += position.size
            else:
                total_size -= position.size

        return total_size

    def get_unrealized_pnl(self, symbol: str) -> float:
        """
        Get unrealized PnL for a symbol.

        Args:
            symbol: Trading symbol

        Returns:
            Unrealized PnL
        """
        if not self.adapter.is_futures_supported():
            return 0.0

        positions = self.adapter.get_positions(symbol)
        total_pnl = 0.0

        for position in positions:
            total_pnl += position.unrealized_pnl

        return total_pnl

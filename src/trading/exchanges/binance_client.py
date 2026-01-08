"""
Binance API adapter implementation.

Direct API integration without CCXT dependency.
"""

import hashlib
import hmac
import logging
import time
from datetime import datetime
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode

import requests

from .base_exchange import (
    BalanceInfo,
    ExchangeAdapter,
    FeeInfo,
    OrderInfo,
    PositionInfo,
    TickerInfo,
)

logger = logging.getLogger(__name__)


class BinanceConfig:
    """Configuration for Binance API client."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        testnet: bool = True,
        futures: bool = True,
        base_url: str = "https://fapi.binance.com",
        testnet_url: str = "https://testnet.binancefuture.com",
    ):
        """
        Initialize Binance API configuration.

        Args:
            api_key: API key
            secret_key: Secret key
            testnet: Use testnet
            futures: Use futures trading
            base_url: Production API URL
            testnet_url: Testnet API URL
        """
        self.api_key = api_key
        self.secret_key = secret_key
        self.testnet = testnet
        self.futures = futures
        self.base_url = testnet_url if testnet else base_url
        self.recv_window = 5000


class BinanceClient(ExchangeAdapter):
    """
    Binance API client implementation.

    Direct integration with Binance REST API.
    """

    def __init__(self, config: BinanceConfig):
        """
        Initialize Binance API adapter.

        Args:
            config: Binance API configuration
        """
        self.config = config
        self.session = requests.Session()
        self.session.headers.update(
            {"X-MBX-APIKEY": config.api_key or "", "Content-Type": "application/json"}
        )
        super().__init__(config)

    def _initialize(self) -> None:
        """Initialize the connection."""
        try:
            # Test connection
            self._test_connection()
            self.is_connected = True
            logger.info(
                f"Connected to Binance {'Testnet' if self.config.testnet else 'Production'}"
            )
        except Exception as e:
            logger.error(f"Failed to initialize Binance API: {e}")
            self.is_connected = False
            raise

    def _test_connection(self) -> None:
        """Test connection to Binance API."""
        try:
            # Ping endpoint
            self._make_request("GET", "/fapi/v1/ping")
            # Jeśli nie ma wyjątku, połączenie jest OK
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            raise

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        signed: bool = False,
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API.

        Args:
            method: HTTP method
            endpoint: API endpoint
            params: Query parameters
            signed: Whether to sign the request

        Returns:
            API response
        """
        url = f"{self.config.base_url}{endpoint}"

        if params is None:
            params = {}

        # Add timestamp for signed requests
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = self.config.recv_window

            # Create signature
            query_string = urlencode(params)
            signature = hmac.new(
                self.config.secret_key.encode("utf-8"),
                query_string.encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()
            params["signature"] = signature

        try:
            if method == "GET":
                response = self.session.get(url, params=params)
            elif method == "POST":
                response = self.session.post(url, params=params)
            elif method == "DELETE":
                response = self.session.delete(url, params=params)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            raise

    def connect(self) -> bool:
        """Connect to Binance API."""
        try:
            self._test_connection()
            self.is_connected = True
            return True
        except Exception as e:
            logger.error(f"Failed to connect: {e}")
            return False

    def disconnect(self) -> None:
        """Disconnect from Binance API."""
        self.session.close()
        self.is_connected = False

    def get_ticker(self, symbol: str) -> TickerInfo:
        """Get current ticker information."""
        try:
            params = {"symbol": symbol}
            response = self._make_request("GET", "/fapi/v1/ticker/24hr", params)

            # Handle missing fields gracefully
            def safe_float(value, default=0.0):
                if value is None or value == "":
                    return default
                try:
                    return float(value)
                except (ValueError, TypeError):
                    return default

            return TickerInfo(
                symbol=response.get("symbol", symbol),
                last_price=safe_float(response.get("lastPrice")),
                bid=safe_float(response.get("bidPrice")),
                ask=safe_float(response.get("askPrice")),
                high_24h=safe_float(response.get("highPrice")),
                low_24h=safe_float(response.get("lowPrice")),
                volume_24h=safe_float(response.get("volume")),
                change_24h=safe_float(response.get("priceChangePercent")),
                timestamp=datetime.fromtimestamp(
                    safe_float(response.get("closeTime", time.time() * 1000)) / 1000
                ),
            )

        except Exception as e:
            logger.error(f"Failed to get ticker for {symbol}: {e}")
            raise

    def get_balance(self, currency: str = "USDT") -> BalanceInfo:
        """Get account balance."""
        try:
            response = self._make_request("GET", "/fapi/v2/account", signed=True)

            for balance in response["assets"]:
                if balance["asset"] == currency:
                    return BalanceInfo(
                        currency=balance["asset"],
                        free=float(balance["availableBalance"]),
                        used=float(balance["initialMargin"]),
                        total=float(balance["walletBalance"]),
                        timestamp=datetime.now(),
                    )

            # Return zero balance if currency not found
            return BalanceInfo(
                currency=currency,
                free=0.0,
                used=0.0,
                total=0.0,
                timestamp=datetime.now(),
            )

        except Exception as e:
            logger.error(f"Failed to get balance for {currency}: {e}")
            raise

    def place_order(
        self,
        symbol: str,
        side: str,
        amount: float,
        price: Optional[float] = None,
        order_type: str = "limit",
    ) -> OrderInfo:
        """Place an order."""
        try:
            params = {
                "symbol": symbol,
                "side": side.upper(),
                "type": order_type.upper(),
                "quantity": amount,
            }

            if order_type.lower() == "limit" and price:
                params["price"] = price
                params["timeInForce"] = "GTC"

            response = self._make_request("POST", "/fapi/v1/order", params, signed=True)

            return OrderInfo(
                order_id=str(response["orderId"]),
                symbol=response["symbol"],
                side=response["side"].lower(),
                type=response["type"].lower(),
                amount=float(response["origQty"]),
                price=float(response["price"]) if response["price"] != "0" else None,
                status=response["status"].lower(),
                filled=float(response["executedQty"]),
                remaining=float(response["origQty"]) - float(response["executedQty"]),
                cost=float(response["cummulativeQuoteQty"]),
                timestamp=datetime.fromtimestamp(response["time"] / 1000),
            )

        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            raise

    def cancel_order(self, order_id: str, symbol: str) -> bool:
        """Cancel an order."""
        try:
            params = {"symbol": symbol, "orderId": order_id}

            response = self._make_request(
                "DELETE", "/fapi/v1/order", params, signed=True
            )
            return response["status"] == "CANCELED"

        except Exception as e:
            logger.error(f"Failed to cancel order {order_id}: {e}")
            return False

    def get_orders(self, symbol: Optional[str] = None) -> List[OrderInfo]:
        """Get open orders."""
        try:
            params = {}
            if symbol:
                params["symbol"] = symbol

            response = self._make_request(
                "GET", "/fapi/v1/openOrders", params, signed=True
            )

            orders = []
            for order_data in response:
                order = OrderInfo(
                    order_id=str(order_data["orderId"]),
                    symbol=order_data["symbol"],
                    side=order_data["side"].lower(),
                    type=order_data["type"].lower(),
                    amount=float(order_data["origQty"]),
                    price=float(order_data["price"])
                    if order_data["price"] != "0"
                    else None,
                    status=order_data["status"].lower(),
                    filled=float(order_data["executedQty"]),
                    remaining=float(order_data["origQty"])
                    - float(order_data["executedQty"]),
                    cost=float(order_data["cummulativeQuoteQty"]),
                    timestamp=datetime.fromtimestamp(order_data["time"] / 1000),
                )
                orders.append(order)

            return orders

        except Exception as e:
            logger.error(f"Failed to get orders: {e}")
            return []

    def get_positions(self, symbol: Optional[str] = None) -> List[PositionInfo]:
        """Get current positions."""
        try:
            response = self._make_request("GET", "/fapi/v2/positionRisk", signed=True)

            positions = []
            for pos_data in response:
                # Filter by symbol if specified
                if symbol and pos_data["symbol"] != symbol:
                    continue

                # Only include positions with size > 0
                if float(pos_data["positionAmt"]) > 0:
                    position = PositionInfo(
                        symbol=pos_data["symbol"],
                        side="long" if float(pos_data["positionAmt"]) > 0 else "short",
                        size=abs(float(pos_data["positionAmt"])),
                        entry_price=float(pos_data["entryPrice"]),
                        mark_price=float(pos_data["markPrice"]),
                        unrealized_pnl=float(pos_data["unRealizedProfit"]),
                        margin_type=pos_data["marginType"],
                        leverage=int(pos_data["leverage"]),
                        liquidation_price=float(pos_data["liquidationPrice"]),
                        timestamp=datetime.now(),
                    )
                    positions.append(position)

            return positions

        except Exception as e:
            logger.error(f"Failed to get positions: {e}")
            return []

    def get_fees(self, symbol: str) -> FeeInfo:
        """Get trading fees."""
        try:
            # Binance doesn't provide per-symbol fees via API
            # Return standard futures fees
            return FeeInfo(
                symbol=symbol,
                maker_fee=0.0002,  # 0.02%
                taker_fee=0.0004,  # 0.04%
                info={"note": "Standard Binance futures fees"},
            )

        except Exception as e:
            logger.error(f"Failed to get fees for {symbol}: {e}")
            return FeeInfo(
                symbol=symbol, maker_fee=0.0, taker_fee=0.0, info={"error": str(e)}
            )

    def get_markets(self) -> List[str]:
        """Get available markets."""
        try:
            response = self._make_request("GET", "/fapi/v1/exchangeInfo")

            markets = []
            for symbol_info in response["symbols"]:
                if symbol_info["status"] == "TRADING":
                    markets.append(symbol_info["symbol"])

            return markets

        except Exception as e:
            logger.error(f"Failed to get markets: {e}")
            return []

    def is_futures_supported(self) -> bool:
        """Check if futures trading is supported."""
        return self.config.futures

    def set_leverage(self, symbol: str, leverage: int) -> bool:
        """
        Set leverage for a symbol.

        Args:
            symbol: Trading symbol
            leverage: Leverage (1-125)

        Returns:
            True if successful
        """
        try:
            params = {"symbol": symbol, "leverage": leverage}

            response = self._make_request(
                "POST", "/fapi/v1/leverage", params, signed=True
            )
            logger.info(f"Set leverage to {leverage}x for {symbol}")
            return True

        except Exception as e:
            logger.error(f"Failed to set leverage for {symbol}: {e}")
            return False

    def set_margin_mode(self, symbol: str, margin_mode: str) -> bool:
        """
        Set margin mode for a symbol.

        Args:
            symbol: Trading symbol
            margin_mode: 'cross' or 'isolated'

        Returns:
            True if successful
        """
        try:
            params = {"symbol": symbol, "marginMode": margin_mode.upper()}

            response = self._make_request(
                "POST", "/fapi/v1/marginType", params, signed=True
            )
            logger.info(f"Set margin mode to {margin_mode} for {symbol}")
            return True

        except Exception as e:
            logger.error(f"Failed to set margin mode for {symbol}: {e}")
            return False

    def get_account_info(self) -> dict:
        """Get comprehensive account information from Binance Futures API."""
        try:
            response = self._make_request("GET", "/fapi/v2/account", signed=True)
            return response
        except Exception as e:
            logger.error(f"Failed to get account info: {e}")
            return {}

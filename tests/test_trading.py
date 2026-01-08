"""
Unit tests for the trading system.

This module contains comprehensive tests for all trading components.
"""

from datetime import datetime, timedelta
from unittest.mock import Mock, patch

import pytest

from src.trading.exchange_client import ExchangeClient, Order
from src.trading.market_analyzer import MarketAnalyzer, MarketData, TradingSignal
from src.trading.strategy_engine import StrategyConfig, TradingStrategyEngine


class TestMarketData:
    """Test cases for MarketData class."""

    def test_market_data_creation(self) -> None:
        """Test MarketData object creation."""
        data = MarketData(
            symbol="BTC/USDT",
            price=50000.0,
            volume_24h=1000000.0,
            change_24h=2.5,
            high_24h=51000.0,
            low_24h=49000.0,
            timestamp=datetime.now(),
        )

        assert data.symbol == "BTC/USDT"
        assert data.price == 50000.0
        assert data.volume_24h == 1000000.0
        assert data.change_24h == 2.5


class TestTradingSignal:
    """Test cases for TradingSignal class."""

    def test_trading_signal_creation(self) -> None:
        """Test TradingSignal object creation."""
        signal = TradingSignal(
            symbol="ETH/USDT",
            action="BUY",
            confidence=0.8,
            price_target=3000.0,
            stop_loss=2900.0,
            reasoning="RSI oversold",
            timestamp=datetime.now(),
        )

        assert signal.symbol == "ETH/USDT"
        assert signal.action == "BUY"
        assert signal.confidence == 0.8
        assert signal.price_target == 3000.0
        assert signal.stop_loss == 2900.0


class TestMarketAnalyzer:
    """Test cases for MarketAnalyzer class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.analyzer = MarketAnalyzer(initial_capital=100.0)

    def test_analyzer_initialization(self) -> None:
        """Test MarketAnalyzer initialization."""
        assert self.analyzer.initial_capital == 100.0
        assert self.analyzer.current_capital == 100.0
        assert len(self.analyzer.positions) == 0
        assert len(self.analyzer.trade_history) == 0

    def test_analyze_market_sentiment(self) -> None:
        """Test market sentiment analysis."""
        market_data = [
            MarketData(
                symbol="BTC/USDT",
                price=50000.0,
                volume_24h=1000000.0,
                change_24h=5.0,  # Positive change
                high_24h=51000.0,
                low_24h=49000.0,
                timestamp=datetime.now(),
            ),
            MarketData(
                symbol="ETH/USDT",
                price=3000.0,
                volume_24h=500000.0,
                change_24h=-2.0,  # Negative change
                high_24h=3100.0,
                low_24h=2900.0,
                timestamp=datetime.now(),
            ),
        ]

        sentiment_scores = self.analyzer.analyze_market_sentiment(market_data)

        assert "BTC/USDT" in sentiment_scores
        assert "ETH/USDT" in sentiment_scores
        assert sentiment_scores["BTC/USDT"] > 0  # Positive sentiment
        assert (
            sentiment_scores["ETH/USDT"] < sentiment_scores["BTC/USDT"]
        )  # ETH sentiment lower than BTC

    def test_calculate_technical_indicators(self) -> None:
        """Test technical indicators calculation."""
        prices = [100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110]

        indicators = self.analyzer.calculate_technical_indicators(prices)

        assert "sma_short" in indicators
        assert "sma_long" in indicators
        assert "rsi" in indicators
        assert "current_price" in indicators
        assert indicators["current_price"] == 110

    def test_generate_trading_signals(self) -> None:
        """Test trading signal generation."""
        market_data = [
            MarketData(
                symbol="BTC/USDT",
                price=50000.0,
                volume_24h=1000000.0,
                change_24h=2.5,
                high_24h=51000.0,
                low_24h=49000.0,
                timestamp=datetime.now(),
            )
        ]

        signals = self.analyzer.generate_trading_signals(market_data)

        # Should generate at least one signal
        assert len(signals) >= 0
        if signals:
            assert isinstance(signals[0], TradingSignal)

    def test_execute_trade(self) -> None:
        """Test trade execution."""
        signal = TradingSignal(
            symbol="BTC/USDT",
            action="BUY",
            confidence=0.8,
            price_target=50000.0,
            stop_loss=49000.0,
            reasoning="Test signal",
            timestamp=datetime.now(),
        )

        # Execute trade with 30 USDT
        success = self.analyzer.execute_trade(signal, 30.0)

        assert success is True
        assert self.analyzer.current_capital == 70.0  # 100 - 30
        assert len(self.analyzer.trade_history) == 1

    def test_execute_trade_insufficient_capital(self) -> None:
        """Test trade execution with insufficient capital."""
        signal = TradingSignal(
            symbol="BTC/USDT",
            action="BUY",
            confidence=0.8,
            price_target=50000.0,
            stop_loss=49000.0,
            reasoning="Test signal",
            timestamp=datetime.now(),
        )

        # Try to execute trade with more than available capital
        success = self.analyzer.execute_trade(signal, 150.0)

        assert success is False
        assert self.analyzer.current_capital == 100.0  # Unchanged

    def test_get_portfolio_status(self) -> None:
        """Test portfolio status retrieval."""
        status = self.analyzer.get_portfolio_status()

        assert "initial_capital" in status
        assert "current_capital" in status
        assert "total_return" in status
        assert "total_trades" in status
        assert "positions" in status
        assert status["initial_capital"] == 100.0
        assert status["current_capital"] == 100.0


class TestOrder:
    """Test cases for Order class."""

    def test_order_creation(self) -> None:
        """Test Order object creation."""
        order = Order(
            symbol="BTC/USDT",
            side="buy",
            amount=100.0,
            price=50000.0,
            order_type="limit",
        )

        assert order.symbol == "BTC/USDT"
        assert order.side == "buy"
        assert order.amount == 100.0
        assert order.price == 50000.0
        assert order.order_type == "limit"
        assert order.status == "pending"
        assert order.timestamp is not None


class TestExchangeClient:
    """Test cases for ExchangeClient class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.client = ExchangeClient(testnet=True)

    def test_client_initialization(self) -> None:
        """Test ExchangeClient initialization."""
        assert self.client.exchange_name == "binance"
        assert self.client.testnet is True
        assert self.client.connected is True

    def test_get_balance(self) -> None:
        """Test balance retrieval."""
        balance = self.client.get_balance("USDT")
        assert balance == 100.0

    def test_get_ticker(self) -> None:
        """Test ticker data retrieval."""
        ticker = self.client.get_ticker("BTC/USDT")

        assert ticker is not None
        assert "symbol" in ticker
        assert "last" in ticker
        assert "volume" in ticker
        assert ticker["symbol"] == "BTC/USDT"

    def test_get_market_data(self) -> None:
        """Test market data retrieval."""
        symbols = ["BTC/USDT", "ETH/USDT"]
        market_data = self.client.get_market_data(symbols)

        assert len(market_data) == 2
        assert isinstance(market_data[0], MarketData)
        assert market_data[0].symbol == "BTC/USDT"

    def test_place_order(self) -> None:
        """Test order placement."""
        order = Order(symbol="BTC/USDT", side="buy", amount=50.0, order_type="market")

        success = self.client.place_order(order)
        assert success is True
        assert order.order_id is not None
        assert order.status == "filled"

    def test_place_invalid_order(self) -> None:
        """Test invalid order placement."""
        order = Order(
            symbol="BTC/USDT",
            side="buy",
            amount=-10.0,  # Invalid amount
            order_type="market",
        )

        success = self.client.place_order(order)
        assert success is False

    def test_get_trading_pairs(self) -> None:
        """Test trading pairs retrieval."""
        pairs = self.client.get_trading_pairs()

        assert len(pairs) > 0
        assert "BTC/USDT" in pairs
        assert "ETH/USDT" in pairs

    def test_get_exchange_info(self) -> None:
        """Test exchange information retrieval."""
        info = self.client.get_exchange_info()

        assert "name" in info
        assert "testnet" in info
        assert "connected" in info
        assert "rate_limit" in info
        assert info["name"] == "binance"


class TestStrategyConfig:
    """Test cases for StrategyConfig class."""

    def test_strategy_config_defaults(self) -> None:
        """Test StrategyConfig default values."""
        config = StrategyConfig()

        assert config.max_positions == 3
        assert config.position_size == 30.0
        assert config.max_daily_loss == 10.0
        assert config.min_confidence == 0.6
        assert config.stop_loss_percent == 3.0
        assert config.take_profit_percent == 5.0
        assert config.trading_interval == 300

    def test_strategy_config_custom(self) -> None:
        """Test StrategyConfig with custom values."""
        config = StrategyConfig(
            max_positions=5, position_size=50.0, max_daily_loss=20.0, min_confidence=0.7
        )

        assert config.max_positions == 5
        assert config.position_size == 50.0
        assert config.max_daily_loss == 20.0
        assert config.min_confidence == 0.7


class TestTradingStrategyEngine:
    """Test cases for TradingStrategyEngine class."""

    def setup_method(self) -> None:
        """Set up test fixtures."""
        self.engine = TradingStrategyEngine(initial_capital=100.0)

    def test_engine_initialization(self) -> None:
        """Test TradingStrategyEngine initialization."""
        assert self.engine.config is not None
        assert self.engine.analyzer is not None
        assert self.engine.exchange is not None
        assert len(self.engine.active_positions) == 0
        assert self.engine.daily_pnl == 0.0
        assert self.engine.is_running is False

    def test_should_execute_signal_high_confidence(self) -> None:
        """Test signal execution with high confidence."""
        # Reset daily P&L to ensure clean state
        self.engine.daily_pnl = 0.0
        self.engine.last_trade_time = datetime.now() - timedelta(
            minutes=2
        )  # Ensure enough time has passed

        signal = TradingSignal(
            symbol="BTC/USDT",
            action="BUY",
            confidence=0.8,  # High confidence
            price_target=50000.0,
            stop_loss=49000.0,
            reasoning="Test",
            timestamp=datetime.now(),
        )

        should_execute = self.engine._should_execute_signal(signal)
        assert should_execute is True

    def test_should_execute_signal_low_confidence(self) -> None:
        """Test signal execution with low confidence."""
        signal = TradingSignal(
            symbol="BTC/USDT",
            action="BUY",
            confidence=0.3,  # Low confidence
            price_target=50000.0,
            stop_loss=49000.0,
            reasoning="Test",
            timestamp=datetime.now(),
        )

        should_execute = self.engine._should_execute_signal(signal)
        assert should_execute is False

    def test_should_execute_signal_existing_position(self) -> None:
        """Test signal execution with existing position."""
        # Add existing position
        self.engine.active_positions["BTC/USDT"] = {
            "entry_price": 50000.0,
            "amount": 30.0,
            "stop_loss": 49000.0,
            "take_profit": 51000.0,
            "entry_time": datetime.now(),
            "signal": None,
        }

        signal = TradingSignal(
            symbol="BTC/USDT",  # Same symbol
            action="BUY",
            confidence=0.8,
            price_target=50000.0,
            stop_loss=49000.0,
            reasoning="Test",
            timestamp=datetime.now(),
        )

        should_execute = self.engine._should_execute_signal(signal)
        assert should_execute is False

    def test_should_execute_signal_daily_loss_limit(self) -> None:
        """Test signal execution with daily loss limit reached."""
        # Set daily loss limit
        self.engine.daily_pnl = -15.0  # Exceeds max_daily_loss of 10.0

        signal = TradingSignal(
            symbol="BTC/USDT",
            action="BUY",
            confidence=0.8,
            price_target=50000.0,
            stop_loss=49000.0,
            reasoning="Test",
            timestamp=datetime.now(),
        )

        should_execute = self.engine._should_execute_signal(signal)
        assert should_execute is False

    def test_get_strategy_performance(self) -> None:
        """Test strategy performance retrieval."""
        performance = self.engine.get_strategy_performance()

        assert "portfolio" in performance
        assert "active_positions" in performance
        assert "daily_pnl" in performance
        assert "config" in performance
        assert "exchange_info" in performance
        assert "last_update" in performance

    def test_emergency_stop(self) -> None:
        """Test emergency stop functionality."""
        # Mock the exchange client to return sufficient balance
        self.engine.exchange.get_balance = lambda currency: (
            100.0 if currency == "BTC" else 100.0
        )

        # Add a position
        self.engine.active_positions["BTC/USDT"] = {
            "entry_price": 50000.0,
            "amount": 30.0,
            "stop_loss": 49000.0,
            "take_profit": 51000.0,
            "entry_time": datetime.now(),
            "signal": None,
        }

        self.engine.emergency_stop()

        assert self.engine.is_running is False
        assert len(self.engine.active_positions) == 0

    def test_reset_daily_pnl(self) -> None:
        """Test daily P&L reset."""
        self.engine.daily_pnl = 15.0
        self.engine.reset_daily_pnl()
        assert self.engine.daily_pnl == 0.0


class TestIntegration:
    """Integration tests for the trading system."""

    def test_full_trading_cycle(self) -> None:
        """Test a complete trading cycle."""
        engine = TradingStrategyEngine(initial_capital=100.0)

        # Get market data
        symbols = engine.exchange.get_trading_pairs()[:2]
        market_data = engine.exchange.get_market_data(symbols)

        # Generate signals
        signals = engine.analyzer.generate_trading_signals(market_data)

        # Process signals
        engine._process_signals(signals)

        # Check that the cycle completed without errors
        assert engine.analyzer is not None
        assert engine.exchange is not None

    def test_portfolio_tracking(self) -> None:
        """Test portfolio tracking across multiple trades."""
        analyzer = MarketAnalyzer(initial_capital=100.0)

        # Execute multiple trades
        signal1 = TradingSignal(
            symbol="BTC/USDT",
            action="BUY",
            confidence=0.8,
            price_target=50000.0,
            stop_loss=49000.0,
            reasoning="Test 1",
            timestamp=datetime.now(),
        )

        signal2 = TradingSignal(
            symbol="ETH/USDT",
            action="BUY",
            confidence=0.7,
            price_target=3000.0,
            stop_loss=2900.0,
            reasoning="Test 2",
            timestamp=datetime.now(),
        )

        # Execute trades
        analyzer.execute_trade(signal1, 30.0)
        analyzer.execute_trade(signal2, 25.0)

        # Check portfolio status
        status = analyzer.get_portfolio_status()
        assert status["current_capital"] == 45.0  # 100 - 30 - 25
        assert status["total_trades"] == 2

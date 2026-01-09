"""
Market analyzer for cryptocurrency trading.

This module provides tools for analyzing market data, technical indicators,
and sentiment analysis for trading decisions.
"""

import logging
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands
from ta.trend import MACD, SMAIndicator, EMAIndicator

# Add src/ml to path for ML imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

logger = logging.getLogger(__name__)


@dataclass
class MarketData:
    """Market data structure for analysis."""

    symbol: str
    price: float
    volume_24h: float
    change_24h: float
    high_24h: float
    low_24h: float
    timestamp: datetime


@dataclass
class TradingSignal:
    """Trading signal with confidence level."""

    symbol: str
    action: str  # 'BUY', 'SELL', 'HOLD'
    confidence: float  # 0.0 to 1.0
    price_target: float
    stop_loss: float
    reasoning: str
    timestamp: datetime


class MarketAnalyzer:
    """Advanced market analyzer for cryptocurrency trading."""

    def __init__(self, initial_capital: float = 100.0, use_ml: bool = True):
        """
        Initialize the market analyzer.

        Args:
            initial_capital: Starting capital in USDT
            use_ml: Whether to use ML model for predictions (default: True)
        """
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions: Dict[str, Dict] = {}
        self.trade_history: List[Dict] = []
        self.use_ml = use_ml

        # Initialize ML predictor if enabled
        self.ml_predictor = None
        if use_ml:
            try:
                from src.ml.predictor import TradingPredictor
                self.ml_predictor = TradingPredictor()
                if self.ml_predictor.is_model_available():
                    logger.info("✅ ML model loaded successfully - AI-powered predictions enabled")
                else:
                    logger.warning(
                        "⚠️ ML model not found - falling back to heuristic indicators. "
                        "Train a model with: python train_model.py"
                    )
                    self.use_ml = False
            except Exception as e:
                logger.warning(f"⚠️ ML predictor initialization failed: {e}. Using heuristic indicators.")
                self.use_ml = False

        logger.info(f"MarketAnalyzer initialized with {initial_capital} USDT (ML: {self.use_ml})")

    def analyze_market_sentiment(
        self, market_data: List[MarketData]
    ) -> Dict[str, float]:
        """
        Analyze market sentiment based on price movements and volume.

        Args:
            market_data: List of market data points

        Returns:
            Dictionary with sentiment scores for each symbol
        """
        sentiment_scores = {}

        for data in market_data:
            # Calculate sentiment based on price change and volume
            price_momentum = data.change_24h / 100.0  # Normalize to -1 to 1
            volume_factor = min(data.volume_24h / 1000000, 1.0)  # Normalize volume

            # Combine factors for sentiment score
            sentiment = price_momentum * 0.7 + volume_factor * 0.3
            sentiment_scores[data.symbol] = max(-1.0, min(1.0, sentiment))

            logger.debug(
                f"Sentiment for {data.symbol}: {sentiment_scores[data.symbol]:.3f}"
            )

        return sentiment_scores

    def calculate_technical_indicators(self, prices: List[float]) -> Dict[str, float]:
        """
        Calculate technical indicators using the ta library.

        Args:
            prices: List of historical prices

        Returns:
            Dictionary with technical indicators
        """
        if len(prices) < 2:
            return {}

        try:
            # Convert to pandas Series for ta library
            price_series = pd.Series(prices)
            
            indicators = {}
            indicators["current_price"] = prices[-1]

            # Simple Moving Averages (SMA)
            if len(prices) >= 5:
                sma_short_indicator = SMAIndicator(price_series, window=5)
                indicators["sma_short"] = sma_short_indicator.sma_indicator().iloc[-1]
            else:
                indicators["sma_short"] = np.mean(prices)

            if len(prices) >= 20:
                sma_long_indicator = SMAIndicator(price_series, window=20)
                indicators["sma_long"] = sma_long_indicator.sma_indicator().iloc[-1]
            else:
                indicators["sma_long"] = np.mean(prices)

            # Exponential Moving Averages (EMA)
            if len(prices) >= 12:
                ema_short_indicator = EMAIndicator(price_series, window=12)
                indicators["ema_short"] = ema_short_indicator.ema_indicator().iloc[-1]

            if len(prices) >= 26:
                ema_long_indicator = EMAIndicator(price_series, window=26)
                indicators["ema_long"] = ema_long_indicator.ema_indicator().iloc[-1]

            # Relative Strength Index (RSI)
            if len(prices) >= 14:
                rsi_indicator = RSIIndicator(price_series, window=14)
                indicators["rsi"] = rsi_indicator.rsi().iloc[-1]
            else:
                # Fallback for short price lists
                indicators["rsi"] = 50.0

            # Bollinger Bands
            if len(prices) >= 20:
                bb_indicator = BollingerBands(price_series, window=20, window_dev=2)
                indicators["bb_upper"] = bb_indicator.bollinger_hband().iloc[-1]
                indicators["bb_lower"] = bb_indicator.bollinger_lband().iloc[-1]
                indicators["bb_middle"] = bb_indicator.bollinger_mavg().iloc[-1]
                indicators["bb_width"] = (
                    indicators["bb_upper"] - indicators["bb_lower"]
                ) / indicators["bb_middle"]

            # MACD
            if len(prices) >= 26:
                macd_indicator = MACD(price_series)
                indicators["macd"] = macd_indicator.macd().iloc[-1]
                indicators["macd_signal"] = macd_indicator.macd_signal().iloc[-1]
                indicators["macd_diff"] = macd_indicator.macd_diff().iloc[-1]

            logger.debug(f"Calculated {len(indicators)} technical indicators")
            return indicators

        except Exception as e:
            logger.error(f"Error calculating technical indicators: {e}")
            # Return minimal indicators on error
            return {
                "current_price": prices[-1],
                "sma_short": np.mean(prices[-5:]) if len(prices) >= 5 else prices[-1],
                "sma_long": np.mean(prices[-20:]) if len(prices) >= 20 else prices[-1],
                "rsi": 50.0,
            }

    def _generate_price_history(
        self, current_price: float, length: int = 100, volatility: float = 0.02
    ) -> List[float]:
        """
        Generate realistic price history using geometric Brownian motion (random walk).

        This is used for demo mode to provide the ML model with varying data instead
        of flat arrays. Creates realistic price movement patterns that end at the
        current price.

        Args:
            current_price: Current price to end at
            length: Number of historical points to generate (default: 100)
            volatility: Price volatility (std dev of returns), default 2%

        Returns:
            List of prices ending at current_price
        """
        import random

        # Start from a price slightly different from current
        prices = []
        price = current_price * (1 + random.uniform(-0.05, 0.05))  # Start ±5% from current

        for i in range(length - 1):
            # Geometric Brownian motion: price *= (1 + random_return)
            # Random return with small drift toward current price
            drift = (current_price - price) / current_price * 0.01  # Gentle pull toward current
            random_return = random.gauss(drift, volatility)  # Mean=drift, std=volatility

            price *= (1 + random_return)
            price = max(price, current_price * 0.5)  # Floor at 50% of current
            price = min(price, current_price * 1.5)  # Ceiling at 150% of current
            prices.append(price)

        # Ensure last price is current price
        prices.append(current_price)

        return prices

    def generate_trading_signals(
        self, market_data: List[MarketData]
    ) -> List[TradingSignal]:
        """
        Generate trading signals based on market analysis.

        Args:
            market_data: List of market data points

        Returns:
            List of trading signals
        """
        signals = []
        sentiment_scores = self.analyze_market_sentiment(market_data)

        for data in market_data:
            # Generate realistic historical prices using random walk
            # In production, this would fetch real historical data from the exchange API
            historical_prices = self._generate_price_history(data.price, length=21)
            indicators = self.calculate_technical_indicators(historical_prices)

            if not indicators:
                continue

            # Generate signal based on indicators and sentiment
            signal = self._create_signal(
                data, indicators, sentiment_scores.get(data.symbol, 0)
            )
            if signal:
                signals.append(signal)

        return signals

    def _create_signal(
        self, data: MarketData, indicators: Dict[str, float], sentiment: float
    ) -> Optional[TradingSignal]:
        """
        Create a trading signal based on indicators and sentiment.

        Uses ML model for predictions if available, otherwise falls back to heuristic rules.

        Args:
            data: Market data
            indicators: Technical indicators
            sentiment: Sentiment score

        Returns:
            Trading signal or None
        """
        current_price = data.price
        rsi = indicators.get("rsi", 50)
        sma_short = indicators.get("sma_short", current_price)
        sma_long = indicators.get("sma_long", current_price)
        bb_upper = indicators.get("bb_upper")
        bb_lower = indicators.get("bb_lower")
        macd = indicators.get("macd")
        macd_signal = indicators.get("macd_signal")

        # Signal logic
        action = "HOLD"
        confidence = 0.5
        reasoning = []

        # 🤖 ML-POWERED PREDICTION (if model is available)
        if self.use_ml and self.ml_predictor and self.ml_predictor.is_model_available():
            try:
                # Generate realistic price history for ML prediction
                # In demo mode, this creates varying data instead of flat arrays
                # In production, this would ideally use real historical data from exchange
                price_history = self._generate_price_history(current_price, length=100)
                ml_result = self.ml_predictor.predict(price_history)

                if ml_result["ml_enabled"]:
                    # Use ML prediction as primary signal
                    action = ml_result["signal"]
                    confidence = ml_result["confidence"]
                    reasoning.append(
                        f"🤖 ML model prediction (prob={ml_result['prediction']:.3f})"
                    )
                    logger.info(f"ML prediction used: {action} with confidence {confidence:.3f}")

                    # Combine with sentiment for adjustment
                    if sentiment > 0.3 and action == "BUY":
                        confidence = min(confidence + 0.1, 1.0)
                        reasoning.append("Positive sentiment confirms ML signal")
                    elif sentiment < -0.3 and action == "SELL":
                        confidence = min(confidence + 0.1, 1.0)
                        reasoning.append("Negative sentiment confirms ML signal")

                    # Skip heuristic logic if ML signal is strong enough
                    if confidence > 0.6:
                        # Calculate price targets
                        if action == "BUY":
                            price_target = current_price * 1.05
                            stop_loss = current_price * 0.97
                        elif action == "SELL":
                            price_target = current_price * 0.95
                            stop_loss = current_price * 1.03
                        else:
                            return None

                        return TradingSignal(
                            symbol=data.symbol,
                            action=action,
                            confidence=confidence,
                            price_target=price_target,
                            stop_loss=stop_loss,
                            reasoning=", ".join(reasoning),
                            timestamp=datetime.now(),
                        )
            except Exception as e:
                logger.warning(f"ML prediction failed: {e}. Using heuristic indicators.")
                reasoning.append("ML prediction failed, using heuristics")

        # RSI conditions (oversold/overbought)
        if rsi < 30:
            action = "BUY"
            confidence += 0.2
            reasoning.append(f"RSI oversold ({rsi:.1f})")
        elif rsi > 70:
            action = "SELL"
            confidence += 0.2
            reasoning.append(f"RSI overbought ({rsi:.1f})")

        # Moving average crossover
        if sma_short > sma_long and action == "HOLD":
            action = "BUY"
            confidence += 0.15
            reasoning.append("Golden cross (SMA short > SMA long)")
        elif sma_short < sma_long and action == "HOLD":
            action = "SELL"
            confidence += 0.15
            reasoning.append("Death cross (SMA short < SMA long)")

        # Bollinger Bands - price touching bands
        if bb_lower and bb_upper:
            if current_price <= bb_lower:
                if action == "HOLD":
                    action = "BUY"
                confidence += 0.15
                reasoning.append("Price at lower Bollinger Band")
            elif current_price >= bb_upper:
                if action == "HOLD":
                    action = "SELL"
                confidence += 0.15
                reasoning.append("Price at upper Bollinger Band")

        # MACD crossover
        if macd is not None and macd_signal is not None:
            if macd > macd_signal and action == "HOLD":
                action = "BUY"
                confidence += 0.1
                reasoning.append("MACD bullish crossover")
            elif macd < macd_signal and action == "HOLD":
                action = "SELL"
                confidence += 0.1
                reasoning.append("MACD bearish crossover")

        # Sentiment adjustment
        if sentiment > 0.3 and action == "BUY":
            confidence += 0.1
            reasoning.append("Positive sentiment")
        elif sentiment < -0.3 and action == "SELL":
            confidence += 0.1
            reasoning.append("Negative sentiment")

        # Calculate price targets
        if action == "BUY":
            price_target = current_price * 1.05  # 5% target
            stop_loss = current_price * 0.97  # 3% stop loss
        elif action == "SELL":
            price_target = current_price * 0.95  # 5% target
            stop_loss = current_price * 1.03  # 3% stop loss
        else:
            return None  # No signal for HOLD

        confidence = min(confidence, 1.0)

        return TradingSignal(
            symbol=data.symbol,
            action=action,
            confidence=confidence,
            price_target=price_target,
            stop_loss=stop_loss,
            reasoning=", ".join(reasoning),
            timestamp=datetime.now(),
        )

    def execute_trade(self, signal: TradingSignal, amount: float) -> bool:
        """
        Execute a trade based on the signal.

        Args:
            signal: Trading signal
            amount: Amount to trade in USDT

        Returns:
            True if trade was successful
        """
        if amount > self.current_capital:
            logger.warning(f"Insufficient capital: {amount} > {self.current_capital}")
            return False

        # Simulate trade execution
        trade = {
            "symbol": signal.symbol,
            "action": signal.action,
            "amount": amount,
            "price": signal.price_target,  # Simplified
            "timestamp": signal.timestamp,
            "confidence": signal.confidence,
        }

        self.trade_history.append(trade)
        self.current_capital -= amount

        logger.info(f"Executed {signal.action} trade: {signal.symbol} - {amount} USDT")
        return True

    def get_portfolio_status(self) -> Dict:
        """
        Get current portfolio status.

        Returns:
            Portfolio status dictionary
        """
        return {
            "initial_capital": self.initial_capital,
            "current_capital": self.current_capital,
            "total_return": (
                (self.current_capital - self.initial_capital) / self.initial_capital
            )
            * 100,
            "total_trades": len(self.trade_history),
            "positions": self.positions,
        }

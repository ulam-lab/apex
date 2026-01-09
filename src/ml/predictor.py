"""
Trading Predictor for Real-time ML Inference

Loads trained LSTM model and makes predictions on market data.
"""

import logging
import os
from typing import List, Optional

import numpy as np
import pandas as pd
import torch

from ml_frameworks_comparison import PyTorchTradingModel

logger = logging.getLogger(__name__)


class TradingPredictor:
    """Make real-time trading predictions using trained LSTM model."""

    def __init__(self, model_path: str = "models/lstm_trading_model.pth", device: str = "auto"):
        """
        Initialize the trading predictor.

        Args:
            model_path: Path to the trained model file
            device: Device to use ('auto', 'cuda', 'cpu')
        """
        # Resolve model path relative to project root
        if not os.path.isabs(model_path):
            # Get project root (parent of src/ directory)
            current_file = os.path.abspath(__file__)
            src_dir = os.path.dirname(os.path.dirname(current_file))
            project_root = os.path.dirname(src_dir)
            model_path = os.path.join(project_root, model_path)

        self.model_path = model_path

        # Set device
        if device == "auto":
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        self.model: Optional[PyTorchTradingModel] = None
        self.sequence_length = 50  # Will be loaded from checkpoint
        self.is_loaded = False

        # Load model if it exists
        if os.path.exists(model_path):
            self.load_model()
        else:
            logger.warning(
                f"Model file not found at {model_path}. "
                "Predictor initialized but model not loaded. "
                "Train a model first or predictions will fail."
            )

    def load_model(self):
        """Load the trained model from file."""
        try:
            checkpoint = torch.load(self.model_path, map_location=self.device)

            # Create model with saved hyperparameters
            self.model = PyTorchTradingModel(
                input_size=checkpoint["input_size"],
                hidden_size=checkpoint["hidden_size"],
                num_layers=checkpoint["num_layers"],
            )

            self.model.load_state_dict(checkpoint["model_state_dict"])
            self.model.to(self.device)
            self.model.eval()
            self.sequence_length = checkpoint["sequence_length"]
            self.is_loaded = True

            logger.info(f"Model loaded from {self.model_path} on {self.device}")

        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.is_loaded = False
            raise

    def prepare_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Calculate technical indicators as features.

        Args:
            df: DataFrame with OHLCV data

        Returns:
            Feature matrix
        """
        features = []

        # Price-based features (normalized)
        features.append(df["close"].pct_change().fillna(0).values)
        features.append(df["volume"].pct_change().fillna(0).values)

        # RSI
        delta = df["close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        features.append(rsi.fillna(50).values / 100.0)  # Normalize to [0, 1]

        # Moving averages (as price ratios)
        sma_20 = df["close"].rolling(window=20).mean()
        sma_50 = df["close"].rolling(window=50).mean()
        features.append((df["close"] / sma_20).fillna(1).values)
        features.append((df["close"] / sma_50).fillna(1).values)

        # Bollinger Bands
        bb_middle = df["close"].rolling(window=20).mean()
        bb_std = df["close"].rolling(window=20).std()
        bb_upper = bb_middle + (bb_std * 2)
        bb_lower = bb_middle - (bb_std * 2)
        features.append(((df["close"] - bb_lower) / (bb_upper - bb_lower)).fillna(0.5).values)

        # MACD
        ema_12 = df["close"].ewm(span=12, adjust=False).mean()
        ema_26 = df["close"].ewm(span=26, adjust=False).mean()
        macd = ema_12 - ema_26
        features.append(macd.fillna(0).values / df["close"].values)

        # Volatility (normalized)
        volatility = df["close"].rolling(window=20).std()
        features.append((volatility / df["close"]).fillna(0).values)

        # High-Low spread
        features.append(((df["high"] - df["low"]) / df["close"]).fillna(0).values)

        # Open-Close spread
        features.append(((df["close"] - df["open"]) / df["open"]).fillna(0).values)

        # Stack features
        feature_matrix = np.column_stack(features)

        return feature_matrix

    def predict(self, price_history: List[float], ohlcv_data: Optional[pd.DataFrame] = None) -> dict:
        """
        Make a trading prediction based on price history.

        Args:
            price_history: List of historical prices
            ohlcv_data: Optional DataFrame with full OHLCV data (more accurate)

        Returns:
            Dictionary with prediction results:
            {
                'signal': 'BUY' | 'SELL' | 'HOLD',
                'confidence': float (0.0-1.0),
                'prediction': float (raw model output),
                'ml_enabled': bool
            }
        """
        if not self.is_loaded:
            logger.warning("Model not loaded. Returning neutral prediction.")
            return {
                "signal": "HOLD",
                "confidence": 0.0,
                "prediction": 0.5,
                "ml_enabled": False,
            }

        try:
            # If OHLCV data not provided, create from price history
            if ohlcv_data is None:
                if len(price_history) < self.sequence_length + 50:
                    logger.warning(
                        f"Insufficient price history: {len(price_history)} < {self.sequence_length + 50}"
                    )
                    return {
                        "signal": "HOLD",
                        "confidence": 0.0,
                        "prediction": 0.5,
                        "ml_enabled": False,
                    }

                # Create minimal OHLCV dataframe
                ohlcv_data = pd.DataFrame(
                    {
                        "open": price_history,
                        "high": price_history,  # Simplified
                        "low": price_history,  # Simplified
                        "close": price_history,
                        "volume": [1000000] * len(price_history),  # Placeholder
                    }
                )

            # Prepare features
            features = self.prepare_features(ohlcv_data)

            # Get last sequence
            if len(features) < self.sequence_length:
                logger.warning(f"Insufficient data: {len(features)} < {self.sequence_length}")
                return {
                    "signal": "HOLD",
                    "confidence": 0.0,
                    "prediction": 0.5,
                    "ml_enabled": False,
                }

            last_sequence = features[-self.sequence_length :]

            # Convert to tensor
            X = torch.FloatTensor(last_sequence).unsqueeze(0).to(self.device)

            # Make prediction
            self.model.eval()
            with torch.no_grad():
                output = self.model(X)
                probability = torch.sigmoid(output).item()

            # Convert to trading signal
            if probability > 0.6:
                signal = "BUY"
                confidence = probability
            elif probability < 0.4:
                signal = "SELL"
                confidence = 1.0 - probability
            else:
                signal = "HOLD"
                confidence = 1.0 - abs(probability - 0.5) * 2  # Closer to 0.5 = lower confidence

            logger.info(
                f"ML Prediction: {signal} (probability={probability:.3f}, confidence={confidence:.3f})"
            )

            return {
                "signal": signal,
                "confidence": confidence,
                "prediction": probability,
                "ml_enabled": True,
            }

        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return {
                "signal": "HOLD",
                "confidence": 0.0,
                "prediction": 0.5,
                "ml_enabled": False,
            }

    def is_model_available(self) -> bool:
        """
        Check if a trained model is available.

        Returns:
            True if model is loaded and ready
        """
        return self.is_loaded


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # Test predictor
    predictor = TradingPredictor()

    if predictor.is_model_available():
        # Test with dummy data
        test_prices = [100.0 + i * 0.1 for i in range(100)]
        result = predictor.predict(test_prices)
        logger.info(f"Test prediction: {result}")
    else:
        logger.warning("No trained model available. Train a model first.")

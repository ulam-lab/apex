"""
ML Frameworks Comparison for Apex

This module demonstrates how to use both PyTorch and Keras (with PyTorch backend)
in the Apex trading project. PyTorch is the primary framework for GPU-accelerated
trading strategies, while Keras provides a high-level API for rapid prototyping.
"""

import logging
import os
from typing import List, Tuple

import numpy as np
import pandas as pd

# Configure Keras to use PyTorch backend
os.environ["KERAS_BACKEND"] = "torch"

import keras
import torch
import torch.nn as nn
import torch.optim as optim
from keras import layers, models
from torch.utils.data import DataLoader, TensorDataset

logger = logging.getLogger(__name__)


class PyTorchTradingModel(nn.Module):
    """
    PyTorch-based trading model for price prediction.

    This model uses LSTM layers for time series prediction and is optimized
    for GPU acceleration on RTX series.
    """

    def __init__(
        self, input_size: int = 10, hidden_size: int = 128, num_layers: int = 2
    ):
        super(PyTorchTradingModel, self).__init__()

        self.hidden_size = hidden_size
        self.num_layers = num_layers

        # LSTM layers for time series analysis
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=0.2,
        )

        # Fully connected layers for prediction
        self.fc1 = nn.Linear(hidden_size, 64)
        self.fc2 = nn.Linear(64, 32)
        self.fc3 = nn.Linear(32, 1)

        # Dropout for regularization
        self.dropout = nn.Dropout(0.3)
        self.relu = nn.ReLU()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through the model.

        Args:
            x: Input tensor of shape (batch_size, sequence_length, features)

        Returns:
            Predicted price movement
        """
        # LSTM forward pass
        lstm_out, _ = self.lstm(x)

        # Take the last output from LSTM
        lstm_out = lstm_out[:, -1, :]

        # Fully connected layers
        x = self.relu(self.fc1(lstm_out))
        x = self.dropout(x)
        x = self.relu(self.fc2(x))
        x = self.dropout(x)
        x = self.fc3(x)

        return x


class KerasTradingModel:
    """
    Keras-based trading model using PyTorch backend.

    This provides a high-level API for rapid prototyping while leveraging
    PyTorch's GPU capabilities under the hood.
    """

    def __init__(self, input_size: int = 10, sequence_length: int = 50):
        self.input_size = input_size
        self.sequence_length = sequence_length
        self.model = None

    def build_model(self) -> keras.Model:
        """
        Build a Keras model with PyTorch backend.

        Returns:
            Compiled Keras model
        """
        model = models.Sequential(
            [
                # LSTM layers
                layers.LSTM(
                    128,
                    return_sequences=True,
                    input_shape=(self.sequence_length, self.input_size),
                ),
                layers.Dropout(0.2),
                layers.LSTM(64, return_sequences=False),
                layers.Dropout(0.2),
                # Dense layers
                layers.Dense(32, activation="relu"),
                layers.Dropout(0.3),
                layers.Dense(1, activation="linear"),
            ]
        )

        # Compile model
        model.compile(optimizer="adam", loss="mse", metrics=["mae"])

        self.model = model
        return model


class MLFrameworkManager:
    """
    Manager class for handling both PyTorch and Keras models in Apex.

    This class provides a unified interface for training and using both frameworks,
    allowing developers to choose the best tool for each specific use case.
    """

    def __init__(self, device: str = "auto"):
        """
        Initialize the ML framework manager.

        Args:
            device: Device to use ('auto', 'cuda', 'cpu')
        """
        if device == "auto":
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        logger.info(f"ML Framework Manager initialized on device: {self.device}")
        logger.info(f"PyTorch version: {torch.__version__}")
        logger.info(f"Keras version: {keras.__version__}")
        logger.info(f"Keras backend: {keras.backend.backend()}")

        # Initialize models
        self.pytorch_model = None
        self.keras_model = None

    def create_pytorch_model(self, input_size: int = 10) -> PyTorchTradingModel:
        """
        Create and configure a PyTorch trading model.

        Args:
            input_size: Number of input features

        Returns:
            Configured PyTorch model
        """
        model = PyTorchTradingModel(input_size=input_size)
        model.to(self.device)
        self.pytorch_model = model

        logger.info(f"PyTorch model created and moved to {self.device}")
        return model

    def create_keras_model(
        self, input_size: int = 10, sequence_length: int = 50
    ) -> keras.Model:
        """
        Create and configure a Keras trading model.

        Args:
            input_size: Number of input features
            sequence_length: Length of input sequences

        Returns:
            Compiled Keras model
        """
        keras_model = KerasTradingModel(
            input_size=input_size, sequence_length=sequence_length
        )
        model = keras_model.build_model()
        self.keras_model = model

        logger.info(f"Keras model created with {keras.backend.backend()} backend")
        return model

    def prepare_trading_data(
        self, price_data: pd.DataFrame, sequence_length: int = 50
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Prepare trading data for model training.

        Args:
            price_data: DataFrame with OHLCV data
            sequence_length: Length of sequences for LSTM

        Returns:
            Tuple of (features, targets) as PyTorch tensors
        """
        # Calculate technical indicators
        features = self._calculate_features(price_data)

        # Create sequences
        X, y = self._create_sequences(features, sequence_length)

        # Convert to PyTorch tensors
        X_tensor = torch.FloatTensor(X).to(self.device)
        y_tensor = torch.FloatTensor(y).to(self.device)

        return X_tensor, y_tensor

    def _calculate_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Calculate technical indicators as features.

        Args:
            df: DataFrame with OHLCV data

        Returns:
            Feature matrix
        """
        features = []

        # Price-based features
        features.append(df["close"].values)
        features.append(df["volume"].values)

        # Technical indicators
        # RSI
        delta = df["close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        features.append(rsi.fillna(50).values)

        # Moving averages
        features.append(
            df["close"].rolling(window=20).mean().fillna(method="bfill").values
        )
        features.append(
            df["close"].rolling(window=50).mean().fillna(method="bfill").values
        )

        # Price changes
        features.append(df["close"].pct_change().fillna(0).values)

        # Volatility
        features.append(df["close"].rolling(window=20).std().fillna(0).values)

        # Volume indicators
        features.append(df["volume"].pct_change().fillna(0).values)

        # High-Low spread
        features.append(((df["high"] - df["low"]) / df["close"]).fillna(0).values)

        # Open-Close spread
        features.append(((df["close"] - df["open"]) / df["open"]).fillna(0).values)

        # Stack features
        feature_matrix = np.column_stack(features)

        # Normalize features
        feature_matrix = (feature_matrix - np.mean(feature_matrix, axis=0)) / np.std(
            feature_matrix, axis=0
        )

        return feature_matrix

    def _create_sequences(
        self, data: np.ndarray, sequence_length: int
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM training.

        Args:
            data: Feature matrix
            sequence_length: Length of input sequences

        Returns:
            Tuple of (X, y) arrays
        """
        X, y = [], []

        for i in range(len(data) - sequence_length):
            X.append(data[i : (i + sequence_length)])
            # Target: next price change
            y.append(data[i + sequence_length, 0])  # Use close price change as target

        return np.array(X), np.array(y)

    def train_pytorch_model(
        self, X: torch.Tensor, y: torch.Tensor, epochs: int = 100, batch_size: int = 32
    ) -> List[float]:
        """
        Train the PyTorch model.

        Args:
            X: Input features
            y: Target values
            epochs: Number of training epochs
            batch_size: Batch size for training

        Returns:
            List of training losses
        """
        if self.pytorch_model is None:
            raise ValueError(
                "PyTorch model not created. Call create_pytorch_model() first."
            )

        # Create data loader
        dataset = TensorDataset(X, y)
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

        # Loss function and optimizer
        criterion = nn.MSELoss()
        optimizer = optim.Adam(self.pytorch_model.parameters(), lr=0.001)

        # Training loop
        losses = []
        self.pytorch_model.train()

        for epoch in range(epochs):
            epoch_loss = 0.0
            for batch_X, batch_y in dataloader:
                optimizer.zero_grad()
                outputs = self.pytorch_model(batch_X)
                loss = criterion(outputs.squeeze(), batch_y)
                loss.backward()
                optimizer.step()
                epoch_loss += loss.item()

            avg_loss = epoch_loss / len(dataloader)
            losses.append(avg_loss)

            if epoch % 10 == 0:
                logger.info(f"PyTorch Epoch {epoch}/{epochs}, Loss: {avg_loss:.6f}")

        return losses

    def train_keras_model(
        self, X: np.ndarray, y: np.ndarray, epochs: int = 100, batch_size: int = 32
    ) -> keras.callbacks.History:
        """
        Train the Keras model.

        Args:
            X: Input features
            y: Target values
            epochs: Number of training epochs
            batch_size: Batch size for training

        Returns:
            Training history
        """
        if self.keras_model is None:
            raise ValueError(
                "Keras model not created. Call create_keras_model() first."
            )

        # Train the model
        history = self.keras_model.fit(
            X, y, epochs=epochs, batch_size=batch_size, validation_split=0.2, verbose=1
        )

        return history

    def predict_pytorch(self, X: torch.Tensor) -> np.ndarray:
        """
        Make predictions using PyTorch model.

        Args:
            X: Input features

        Returns:
            Predictions
        """
        if self.pytorch_model is None:
            raise ValueError("PyTorch model not created.")

        self.pytorch_model.eval()
        with torch.no_grad():
            predictions = self.pytorch_model(X)
            return predictions.cpu().numpy()

    def predict_keras(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions using Keras model.

        Args:
            X: Input features

        Returns:
            Predictions
        """
        if self.keras_model is None:
            raise ValueError("Keras model not created.")

        return self.keras_model.predict(X, verbose=0)


def demonstrate_frameworks():
    """
    Demonstrate the use of both PyTorch and Keras frameworks.
    """
    logger.info("=" * 60)
    logger.info("🤖 Apex ML Frameworks Demonstration")
    logger.info("=" * 60)

    # Initialize framework manager
    manager = MLFrameworkManager()

    # Create sample data (in real project, this would come from market data)
    dates = pd.date_range("2023-01-01", periods=1000, freq="1h")
    np.random.seed(42)

    sample_data = pd.DataFrame(
        {
            "open": np.random.randn(1000).cumsum() + 100,
            "high": np.random.randn(1000).cumsum() + 102,
            "low": np.random.randn(1000).cumsum() + 98,
            "close": np.random.randn(1000).cumsum() + 100,
            "volume": np.random.randint(1000, 10000, 1000),
        },
        index=dates,
    )

    # Prepare data
    X_tensor, y_tensor = manager.prepare_trading_data(sample_data, sequence_length=50)
    X_numpy = X_tensor.cpu().numpy()
    y_numpy = y_tensor.cpu().numpy()

    logger.info(f"Data prepared: {X_tensor.shape} -> {y_tensor.shape}")

    # Create and train PyTorch model
    logger.info("\n🔥 Training PyTorch Model...")
    manager.create_pytorch_model(input_size=10)
    manager.train_pytorch_model(X_tensor, y_tensor, epochs=50, batch_size=32)

    # Create and train Keras model
    logger.info("\n🧠 Training Keras Model (PyTorch backend)...")
    manager.create_keras_model(input_size=10, sequence_length=50)
    manager.train_keras_model(X_numpy, y_numpy, epochs=50, batch_size=32)

    # Make predictions
    logger.info("\n📊 Making Predictions...")
    pytorch_pred = manager.predict_pytorch(X_tensor[:10])
    keras_pred = manager.predict_keras(X_numpy[:10])

    logger.info(f"PyTorch predictions shape: {pytorch_pred.shape}")
    logger.info(f"Keras predictions shape: {keras_pred.shape}")

    # Compare predictions
    logger.info("\n📈 Prediction Comparison (first 5 values):")
    for i in range(5):
        logger.info(
            f"Sample {i}: PyTorch={pytorch_pred[i,0]:.4f}, Keras={keras_pred[i,0]:.4f}"
        )

    logger.info("\n✅ Framework demonstration completed!")
    logger.info("=" * 60)


def main():
    """Main entry point for ML frameworks demonstration."""
    import argparse

    parser = argparse.ArgumentParser(description="Apex ML Frameworks Demo")
    parser.add_argument(
        "--epochs", type=int, default=50, help="Number of training epochs"
    )
    parser.add_argument(
        "--batch-size", type=int, default=32, help="Batch size for training"
    )
    parser.add_argument(
        "--sequence-length", type=int, default=50, help="Sequence length for LSTM"
    )
    parser.add_argument(
        "--input-size", type=int, default=10, help="Number of input features"
    )
    parser.add_argument(
        "--device",
        choices=["auto", "cuda", "cpu"],
        default="auto",
        help="Device to use",
    )

    parser.parse_args()

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    # Run demonstration
    demonstrate_frameworks()


if __name__ == "__main__":
    main()

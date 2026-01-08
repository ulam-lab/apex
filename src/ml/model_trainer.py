"""
Model Trainer for LSTM Trading Model

Trains PyTorch LSTM models on historical cryptocurrency data.
"""

import logging
import os
from typing import Optional, Tuple

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from torch.utils.data import DataLoader, TensorDataset

from ml_frameworks_comparison import PyTorchTradingModel

logger = logging.getLogger(__name__)


class ModelTrainer:
    """Train and evaluate PyTorch LSTM models for trading."""

    def __init__(
        self,
        input_size: int = 10,
        hidden_size: int = 128,
        num_layers: int = 2,
        sequence_length: int = 50,
        device: str = "auto",
    ):
        """
        Initialize the model trainer.

        Args:
            input_size: Number of input features
            hidden_size: LSTM hidden layer size
            num_layers: Number of LSTM layers
            sequence_length: Length of input sequences
            device: Device to use ('auto', 'cuda', 'cpu')
        """
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.sequence_length = sequence_length

        # Set device
        if device == "auto":
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        logger.info(f"Model Trainer initialized on device: {self.device}")

        # Initialize model
        self.model = PyTorchTradingModel(
            input_size=input_size, hidden_size=hidden_size, num_layers=num_layers
        )
        self.model.to(self.device)

        # Scaler for feature normalization
        self.scaler = StandardScaler()

        # Training history
        self.train_losses = []
        self.val_losses = []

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

    def create_sequences(
        self, data: np.ndarray, target_col: int = 0
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM training.

        Args:
            data: Feature matrix
            target_col: Column index for target variable

        Returns:
            Tuple of (X, y) arrays
        """
        X, y = [], []

        for i in range(len(data) - self.sequence_length - 1):
            X.append(data[i : (i + self.sequence_length)])
            # Target: next price change (binary: 1 if up, 0 if down)
            next_price_change = data[i + self.sequence_length, target_col]
            y.append(1.0 if next_price_change > 0 else 0.0)

        return np.array(X), np.array(y)

    def prepare_data(
        self, df: pd.DataFrame, test_size: float = 0.2, val_size: float = 0.1, batch_size: int = 16
    ) -> Tuple[DataLoader, DataLoader, DataLoader]:
        """
        Prepare data for training.

        Args:
            df: DataFrame with OHLCV data
            test_size: Proportion of data for testing
            val_size: Proportion of training data for validation
            batch_size: Batch size for DataLoaders

        Returns:
            Tuple of (train_loader, val_loader, test_loader)
        """
        logger.info("Preparing features...")
        features = self.prepare_features(df)

        logger.info("Creating sequences...")
        X, y = self.create_sequences(features)

        logger.info(f"Created {len(X)} sequences with shape {X.shape}")

        # Split data
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=test_size, shuffle=False
        )

        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_size, shuffle=False
        )

        logger.info(
            f"Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)} samples"
        )

        # Convert to PyTorch tensors
        X_train_tensor = torch.FloatTensor(X_train).to(self.device)
        y_train_tensor = torch.FloatTensor(y_train).to(self.device)

        X_val_tensor = torch.FloatTensor(X_val).to(self.device)
        y_val_tensor = torch.FloatTensor(y_val).to(self.device)

        X_test_tensor = torch.FloatTensor(X_test).to(self.device)
        y_test_tensor = torch.FloatTensor(y_test).to(self.device)

        # Create data loaders
        train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
        val_dataset = TensorDataset(X_val_tensor, y_val_tensor)
        test_dataset = TensorDataset(X_test_tensor, y_test_tensor)

        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)

        return train_loader, val_loader, test_loader

    def train(
        self,
        train_loader: DataLoader,
        val_loader: DataLoader,
        epochs: int = 100,
        learning_rate: float = 0.001,
        patience: int = 10,
        weight_decay: float = 0.0001,
    ) -> dict:
        """
        Train the model.

        Args:
            train_loader: Training data loader
            val_loader: Validation data loader
            epochs: Number of training epochs
            learning_rate: Learning rate
            patience: Early stopping patience
            weight_decay: L2 regularization strength

        Returns:
            Training history dictionary
        """
        criterion = nn.BCEWithLogitsLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=learning_rate, weight_decay=weight_decay)

        # Learning rate scheduler - reduce LR when validation loss plateaus
        # Production-grade: very patient and gentle reductions
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode='min', factor=0.8, patience=50, verbose=True, min_lr=1e-10
        )

        best_val_loss = float("inf")
        patience_counter = 0

        logger.info(f"Starting training for {epochs} epochs...")

        for epoch in range(epochs):
            # Training phase
            self.model.train()
            train_loss = 0.0
            train_correct = 0
            train_total = 0

            for batch_X, batch_y in train_loader:
                optimizer.zero_grad()
                outputs = self.model(batch_X).squeeze()
                loss = criterion(outputs, batch_y)
                loss.backward()

                # Gradient clipping to prevent exploding gradients
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)

                optimizer.step()

                train_loss += loss.item()

                # Calculate accuracy
                predictions = (torch.sigmoid(outputs) > 0.5).float()
                train_correct += (predictions == batch_y).sum().item()
                train_total += batch_y.size(0)

            avg_train_loss = train_loss / len(train_loader)
            train_accuracy = 100.0 * train_correct / train_total

            # Validation phase
            self.model.eval()
            val_loss = 0.0
            val_correct = 0
            val_total = 0

            with torch.no_grad():
                for batch_X, batch_y in val_loader:
                    outputs = self.model(batch_X).squeeze()
                    loss = criterion(outputs, batch_y)
                    val_loss += loss.item()

                    predictions = (torch.sigmoid(outputs) > 0.5).float()
                    val_correct += (predictions == batch_y).sum().item()
                    val_total += batch_y.size(0)

            avg_val_loss = val_loss / len(val_loader)
            val_accuracy = 100.0 * val_correct / val_total

            self.train_losses.append(avg_train_loss)
            self.val_losses.append(avg_val_loss)

            # Update learning rate based on validation loss
            scheduler.step(avg_val_loss)

            # Log progress (less frequently for long training)
            current_lr = optimizer.param_groups[0]['lr']
            log_interval = 50 if epochs > 1000 else 10
            if epoch % log_interval == 0 or epoch == epochs - 1:
                logger.info(
                    f"Epoch {epoch + 1}/{epochs} - "
                    f"Train Loss: {avg_train_loss:.4f}, Train Acc: {train_accuracy:.2f}% - "
                    f"Val Loss: {avg_val_loss:.4f}, Val Acc: {val_accuracy:.2f}% - "
                    f"LR: {current_lr:.6f}"
                )

            # Early stopping
            if avg_val_loss < best_val_loss:
                best_val_loss = avg_val_loss
                patience_counter = 0
                # Save best model
                self.save_model("models/best_model.pth")
            else:
                patience_counter += 1
                if patience_counter >= patience:
                    logger.info(f"Early stopping at epoch {epoch + 1}")
                    break

        return {
            "train_losses": self.train_losses,
            "val_losses": self.val_losses,
            "final_train_loss": self.train_losses[-1],
            "final_val_loss": self.val_losses[-1],
            "best_val_loss": best_val_loss,
        }

    def evaluate(self, test_loader: DataLoader) -> dict:
        """
        Evaluate the model on test data.

        Args:
            test_loader: Test data loader

        Returns:
            Evaluation metrics dictionary
        """
        self.model.eval()
        test_loss = 0.0
        test_correct = 0
        test_total = 0
        all_predictions = []
        all_targets = []

        criterion = nn.BCEWithLogitsLoss()

        with torch.no_grad():
            for batch_X, batch_y in test_loader:
                outputs = self.model(batch_X).squeeze()
                loss = criterion(outputs, batch_y)
                test_loss += loss.item()

                predictions = (torch.sigmoid(outputs) > 0.5).float()
                test_correct += (predictions == batch_y).sum().item()
                test_total += batch_y.size(0)

                all_predictions.extend(predictions.cpu().numpy())
                all_targets.extend(batch_y.cpu().numpy())

        avg_test_loss = test_loss / len(test_loader)
        test_accuracy = 100.0 * test_correct / test_total

        logger.info(f"Test Loss: {avg_test_loss:.4f}, Test Accuracy: {test_accuracy:.2f}%")

        return {
            "test_loss": avg_test_loss,
            "test_accuracy": test_accuracy,
            "predictions": all_predictions,
            "targets": all_targets,
        }

    def save_model(self, path: str = "models/lstm_trading_model.pth"):
        """
        Save the trained model.

        Args:
            path: Path to save the model
        """
        os.makedirs(os.path.dirname(path), exist_ok=True)
        torch.save(
            {
                "model_state_dict": self.model.state_dict(),
                "input_size": self.input_size,
                "hidden_size": self.hidden_size,
                "num_layers": self.num_layers,
                "sequence_length": self.sequence_length,
            },
            path,
        )
        logger.info(f"Model saved to {path}")

    def load_model(self, path: str = "models/lstm_trading_model.pth"):
        """
        Load a trained model.

        Args:
            path: Path to the saved model
        """
        checkpoint = torch.load(path, map_location=self.device)
        self.model.load_state_dict(checkpoint["model_state_dict"])
        self.model.to(self.device)
        self.model.eval()
        logger.info(f"Model loaded from {path}")


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # This would be run after collecting data
    logger.info("Model trainer module loaded. Use train_model.py to train models.")

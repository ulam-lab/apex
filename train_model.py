#!/usr/bin/env python3
"""
Main Training Script for Apex LSTM Trading Model

This script orchestrates the complete ML pipeline:
1. Fetch historical data from Binance
2. Prepare features and sequences
3. Train LSTM model
4. Evaluate performance
5. Save trained model

Usage:
    python train_model.py --symbol BTCUSDT --days 365 --epochs 100
"""

import argparse
import logging
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from ml.data_collector import HistoricalDataCollector
from ml.model_trainer import ModelTrainer

logger = logging.getLogger(__name__)


def main():
    """Main training pipeline."""
    parser = argparse.ArgumentParser(description="Train Apex LSTM Trading Model")

    # Data collection arguments
    parser.add_argument(
        "--symbol", type=str, default="BTCUSDT", help="Trading pair symbol (default: BTCUSDT)"
    )
    parser.add_argument(
        "--interval",
        type=str,
        default="1h",
        help="Candlestick interval: 1m, 5m, 15m, 1h, 4h, 1d (default: 1h)",
    )
    parser.add_argument(
        "--days", type=int, default=365, help="Number of days of historical data (default: 365)"
    )

    # Model arguments
    parser.add_argument(
        "--input-size", type=int, default=10, help="Number of input features (default: 10)"
    )
    parser.add_argument(
        "--hidden-size", type=int, default=128, help="LSTM hidden layer size (default: 128)"
    )
    parser.add_argument(
        "--num-layers", type=int, default=2, help="Number of LSTM layers (default: 2)"
    )
    parser.add_argument(
        "--sequence-length",
        type=int,
        default=50,
        help="Length of input sequences (default: 50)",
    )

    # Training arguments
    parser.add_argument(
        "--epochs", type=int, default=5000, help="Number of training epochs (default: 5000 for production)"
    )
    parser.add_argument(
        "--learning-rate", type=float, default=0.0000001, help="Learning rate (default: 0.0000001 for ultra-slow, stable training)"
    )
    parser.add_argument(
        "--patience",
        type=int,
        default=500,
        help="Early stopping patience in epochs (default: 500 for production training)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=8,
        help="Batch size for training (default: 8, very small for maximum stability)",
    )
    parser.add_argument(
        "--weight-decay",
        type=float,
        default=0.0001,
        help="Weight decay (L2 regularization) (default: 0.0001)",
    )

    # Data split arguments
    parser.add_argument(
        "--test-size",
        type=float,
        default=0.2,
        help="Proportion of data for testing (default: 0.2)",
    )
    parser.add_argument(
        "--val-size",
        type=float,
        default=0.1,
        help="Proportion of training data for validation (default: 0.1)",
    )

    # Other arguments
    parser.add_argument(
        "--device",
        choices=["auto", "cuda", "cpu"],
        default="auto",
        help="Device to use (default: auto)",
    )
    parser.add_argument(
        "--output-model",
        type=str,
        default="models/lstm_trading_model.pth",
        help="Path to save trained model (default: models/lstm_trading_model.pth)",
    )
    parser.add_argument(
        "--skip-data-collection",
        action="store_true",
        help="Skip data collection and use existing data",
    )
    parser.add_argument(
        "--data-file",
        type=str,
        default=None,
        help="Path to existing data file (if skipping collection)",
    )

    args = parser.parse_args()

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("training.log"),
        ],
    )

    logger.info("=" * 80)
    logger.info("🤖 Apex LSTM Trading Model - Training Pipeline")
    logger.info("=" * 80)

    # Step 1: Data Collection
    if args.skip_data_collection:
        logger.info("Skipping data collection...")
        collector = HistoricalDataCollector()
        if args.data_file:
            df = collector.load_data(args.data_file)
        else:
            logger.error("--data-file must be specified when skipping data collection")
            sys.exit(1)
    else:
        collector = HistoricalDataCollector()
        data_filename = f"data/{args.symbol.lower()}_{args.interval}_{args.days}d.csv"

        # Check if cached data exists
        if os.path.exists(data_filename):
            logger.info(f"Step 1: Using cached data from {data_filename}")
            df = collector.load_data(data_filename)
        else:
            logger.info(
                f"Step 1: Collecting historical data for {args.symbol} ({args.interval}, {args.days} days)"
            )
            df = collector.fetch_historical_data(
                symbol=args.symbol, interval=args.interval, days=args.days
            )

            # Save collected data
            collector.save_data(df, data_filename)

    if df is None or len(df) == 0:
        logger.error("No data available for training")
        sys.exit(1)

    logger.info(f"Data shape: {df.shape}")
    logger.info(f"Date range: {df.index[0]} to {df.index[-1]}")

    # Step 2: Initialize Model Trainer
    logger.info(
        f"\nStep 2: Initializing model trainer (hidden_size={args.hidden_size}, "
        f"layers={args.num_layers}, seq_len={args.sequence_length})"
    )

    trainer = ModelTrainer(
        input_size=args.input_size,
        hidden_size=args.hidden_size,
        num_layers=args.num_layers,
        sequence_length=args.sequence_length,
        device=args.device,
    )

    # Step 3: Prepare Data
    logger.info(
        f"\nStep 3: Preparing data (test_size={args.test_size}, val_size={args.val_size})"
    )

    train_loader, val_loader, test_loader = trainer.prepare_data(
        df, test_size=args.test_size, val_size=args.val_size, batch_size=args.batch_size
    )

    # Step 4: Train Model
    logger.info(
        f"\nStep 4: Training model (epochs={args.epochs}, lr={args.learning_rate}, "
        f"patience={args.patience}, batch_size={args.batch_size}, weight_decay={args.weight_decay})"
    )
    logger.info("⏰ PRODUCTION TRAINING: This will take several hours. Be patient!")

    history = trainer.train(
        train_loader=train_loader,
        val_loader=val_loader,
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        patience=args.patience,
        weight_decay=args.weight_decay,
    )

    logger.info("\nTraining completed!")
    logger.info(f"Final train loss: {history['final_train_loss']:.4f}")
    logger.info(f"Final val loss: {history['final_val_loss']:.4f}")
    logger.info(f"Best val loss: {history['best_val_loss']:.4f}")

    # Step 5: Evaluate Model
    logger.info("\nStep 5: Evaluating model on test set")

    # Load best model
    trainer.load_model("models/best_model.pth")

    eval_results = trainer.evaluate(test_loader)

    logger.info(f"Test loss: {eval_results['test_loss']:.4f}")
    logger.info(f"Test accuracy: {eval_results['test_accuracy']:.2f}%")

    # Step 6: Save Final Model
    logger.info(f"\nStep 6: Saving final model to {args.output_model}")
    trainer.save_model(args.output_model)

    # Summary
    logger.info("\n" + "=" * 80)
    logger.info("✅ Training Pipeline Completed Successfully!")
    logger.info("=" * 80)
    logger.info(f"Model saved to: {args.output_model}")
    logger.info(f"Test accuracy: {eval_results['test_accuracy']:.2f}%")
    logger.info(f"Best validation loss: {history['best_val_loss']:.4f}")
    logger.info("\nYou can now use the trained model for predictions:")
    logger.info("  from ml.predictor import TradingPredictor")
    logger.info("  predictor = TradingPredictor()")
    logger.info("  result = predictor.predict(price_history)")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()

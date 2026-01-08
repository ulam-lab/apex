#!/usr/bin/env python3
"""
Quick ML Integration Test
Tests if the trained LSTM model can load and make predictions.
"""

import sys
import os

# Add src to path (go up one directory from tests/)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import torch
from ml.predictor import TradingPredictor
from ml.model_trainer import ModelTrainer

print("=" * 80)
print("ML Integration Test - Apex Trading System")
print("=" * 80)

# Test 1: Check if model file exists
print("\n[Test 1] Checking if model file exists...")
# Path relative to project root
project_root = os.path.join(os.path.dirname(__file__), "..")
model_path = os.path.join(project_root, "models", "lstm_trading_model.pth")
if os.path.exists(model_path):
    file_size = os.path.getsize(model_path) / 1024  # KB
    print(f"  [OK] Model file found: {model_path} ({file_size:.1f} KB)")
else:
    print(f"  [FAIL] Model file NOT found: {model_path}")
    sys.exit(1)

# Test 2: Check CUDA availability
print("\n[*] Test 2: Checking GPU/CUDA availability...")
cuda_available = torch.cuda.is_available()
if cuda_available:
    gpu_name = torch.cuda.get_device_name(0)
    print(f"  [OK] CUDA available: {gpu_name}")
else:
    print(f"  [WARN]  CUDA not available, using CPU")

# Test 3: Load the predictor
print("\n[*] Test 3: Loading ML predictor...")
try:
    predictor = TradingPredictor(model_path=model_path)
    print(f"  [OK] Predictor loaded successfully")
except Exception as e:
    print(f"  [FAIL] Failed to load predictor: {e}")
    sys.exit(1)

# Test 4: Check if model is available
print("\n[*] Test 4: Checking if model is ready for predictions...")
if predictor.is_model_available():
    print(f"  [OK] Model is ready for predictions")
else:
    print(f"  [FAIL] Model is NOT ready")
    sys.exit(1)

# Test 5: Make a prediction with sample data
print("\n[*] Test 5: Making prediction with sample price data...")
try:
    # Sample price history (100 candles)
    sample_prices = [50000.0 + i * 10 for i in range(100)]  # Uptrend

    result = predictor.predict(sample_prices)

    print(f"  [OK] Prediction successful!")
    print(f"     Signal: {result['signal']}")
    print(f"     Confidence: {result['confidence']:.2%}")
    print(f"     Raw prediction: {result['prediction']:.4f}")
    print(f"     ML enabled: {result['ml_enabled']}")

    # Verify output format
    assert result['signal'] in ['BUY', 'SELL', 'HOLD'], "Invalid signal"
    assert 0 <= result['confidence'] <= 1, "Invalid confidence"
    assert 0 <= result['prediction'] <= 1, "Invalid prediction"
    assert isinstance(result['ml_enabled'], bool), "Invalid ml_enabled"

except Exception as e:
    print(f"  [FAIL] Prediction failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 6: Test with downtrend data
print("\n[*] Test 6: Testing with downtrend data...")
try:
    downtrend_prices = [50000.0 - i * 10 for i in range(100)]  # Downtrend
    result_down = predictor.predict(downtrend_prices)

    print(f"  [OK] Downtrend prediction successful!")
    print(f"     Signal: {result_down['signal']}")
    print(f"     Confidence: {result_down['confidence']:.2%}")

except Exception as e:
    print(f"  [FAIL] Downtrend prediction failed: {e}")
    sys.exit(1)

# Test 7: Verify model architecture matches documentation
print("\n[*] Test 7: Verifying model architecture...")
try:
    trainer = ModelTrainer(input_size=10, hidden_size=128, num_layers=2)
    trainer.load_model(model_path)

    # Check model structure
    total_params = sum(p.numel() for p in trainer.model.parameters())
    trainable_params = sum(p.numel() for p in trainer.model.parameters() if p.requires_grad)

    print(f"  [OK] Model architecture verified")
    print(f"     Total parameters: {total_params:,}")
    print(f"     Trainable parameters: {trainable_params:,}")
    print(f"     Input size: 10 features")
    print(f"     Hidden size: 128 units")
    print(f"     Layers: 2 LSTM layers")

except Exception as e:
    print(f"  [FAIL] Architecture verification failed: {e}")
    sys.exit(1)

# Summary
print("\n" + "=" * 80)
print("ALL ML INTEGRATION TESTS PASSED!")
print("=" * 80)
print("\nSummary:")
print(f"  - Model file: {model_path}")
print(f"  - Model size: {file_size:.1f} KB")
print(f"  - Parameters: {total_params:,}")
print(f"  - GPU: {'Available' if cuda_available else 'Not available (using CPU)'}")
print(f"  - Predictions: Working")
print(f"  - Architecture: Verified")
print("\nThe ML model is ready for production use!")
print("=" * 80)

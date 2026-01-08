"""
Test Input Data - Verify what data is being passed to ML model.

This test suite exposes the demo mode limitation where flat price data
is passed to the ML predictor, causing identical predictions.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np
import pandas as pd
import pytest

from ml.predictor import TradingPredictor
from trading.market_analyzer import MarketAnalyzer, MarketData
from datetime import datetime


class TestInputDataAnalysis:
    """Test what data is actually being passed to the ML model."""

    def setup_method(self):
        """Set up test fixtures."""
        self.predictor = TradingPredictor()
        self.analyzer = MarketAnalyzer(use_ml=False)  # Disable ML for manual testing

    def test_demo_mode_input_data(self):
        """Test: Verify demo mode passes flat data to ML model."""
        # Simulate what demo mode does
        current_price = 100.0
        flat_price_history = [current_price] * 100

        # Verify the data is flat
        assert len(set(flat_price_history)) == 1, "Demo data should be completely flat"
        assert all(p == current_price for p in flat_price_history), "All prices should be identical"

        # Calculate what features this produces
        price_changes = np.diff(flat_price_history)
        assert np.all(price_changes == 0), "Flat data produces zero price changes"

    def test_flat_vs_varying_data_predictions(self):
        """Test: Compare predictions on flat vs varying data."""
        # Test 1: Flat data (what demo does)
        flat_data = [100] * 100
        result_flat = self.predictor.predict(flat_data)

        # Test 2: Uptrend data
        uptrend_data = [100 + i * 0.5 for i in range(100)]
        result_uptrend = self.predictor.predict(uptrend_data)

        # Test 3: Downtrend data
        downtrend_data = [150 - i * 0.5 for i in range(100)]
        result_downtrend = self.predictor.predict(downtrend_data)

        print("\n=== Input Data Test Results ===")
        print(f"\nFlat Data:     {flat_data[:5]} ... {flat_data[-5:]}")
        print(f"  -> Probability: {result_flat['prediction']:.4f}, Signal: {result_flat['signal']}")

        print(f"\nUptrend Data:  {uptrend_data[:5]} ... {uptrend_data[-5:]}")
        print(f"  -> Probability: {result_uptrend['prediction']:.4f}, Signal: {result_uptrend['signal']}")

        print(f"\nDowntrend Data: {downtrend_data[:5]} ... {downtrend_data[-5:]}")
        print(f"  -> Probability: {result_downtrend['prediction']:.4f}, Signal: {result_downtrend['signal']}")

        # Verify predictions are different (even if slightly)
        assert result_flat['prediction'] != result_uptrend['prediction'], \
            "Flat and uptrend data should produce different predictions"

    def test_market_analyzer_creates_realistic_data(self):
        """Test: Verify MarketAnalyzer._generate_price_history creates varying data."""
        # This test verifies the fix for the flat data bug
        current_price = 100.0

        # Generate price history using the new method
        price_history = self.analyzer._generate_price_history(current_price, length=100)

        # Verify data is varying
        assert len(price_history) == 100, "Should generate 100 points"
        assert price_history[-1] == current_price, "Should end at current price"
        assert len(set(price_history)) > 50, "Should have variation (>50 unique values)"

        # Verify reasonable range
        assert min(price_history) >= current_price * 0.4, "Prices shouldn't drop too low"
        assert max(price_history) <= current_price * 1.6, "Prices shouldn't spike too high"

        print("\n=== Realistic Price History (Bug Fixed!) ===")
        print(f"Price history stats:")
        print(f"  Length: {len(price_history)}")
        print(f"  Min: {min(price_history):.2f}")
        print(f"  Max: {max(price_history):.2f}")
        print(f"  Std Dev: {np.std(price_history):.2f}")
        print(f"  Unique values: {len(set(price_history))}/100")
        print(f"  Ends at current: {price_history[-1] == current_price}")

    def test_prediction_consistency(self):
        """Test: Verify model returns consistent results for identical input."""
        price_data = [100] * 100

        # Make 5 predictions with identical data
        results = [self.predictor.predict(price_data) for _ in range(5)]

        probabilities = [r['prediction'] for r in results]
        signals = [r['signal'] for r in results]

        # All predictions should be identical
        assert len(set(probabilities)) == 1, \
            "Identical input should produce identical predictions"
        assert len(set(signals)) == 1, \
            "Identical input should produce identical signals"

        print("\n=== Prediction Consistency Test ===")
        print(f"5 predictions with identical input:")
        for i, r in enumerate(results, 1):
            print(f"  {i}. Probability: {r['prediction']:.6f}, Signal: {r['signal']}")
        print(f"[OK] Model is deterministic (good!)")

    def test_feature_preparation_from_flat_data(self):
        """Test: Examine features calculated from flat price data."""
        flat_prices = [100] * 100

        # Create OHLCV dataframe (what predictor does internally)
        ohlcv = pd.DataFrame({
            'open': flat_prices,
            'high': flat_prices,
            'low': flat_prices,
            'close': flat_prices,
            'volume': [1000000] * 100
        })

        # Calculate features
        features = self.predictor.prepare_features(ohlcv)

        print("\n=== Features from Flat Data ===")
        print(f"Feature matrix shape: {features.shape}")
        print(f"\nFeature values (last timestep):")
        print(f"  All features: {features[-1]}")

        # Check if features are all zeros/constant
        feature_stds = np.std(features, axis=0)
        print(f"\nFeature standard deviations:")
        for i, std in enumerate(feature_stds):
            print(f"  Feature {i}: {std:.6f}")

        # Most features should be zero or near-zero for flat data
        assert np.sum(feature_stds < 0.01) >= 5, \
            "Most features should be constant/zero for flat data"

    def test_realistic_data_produces_varying_features(self):
        """Test: Realistic price history produces features with variation."""
        current_price = 100.0

        # Generate realistic price history
        price_history = self.analyzer._generate_price_history(current_price, length=100)

        # Create OHLCV dataframe
        ohlcv = pd.DataFrame({
            'open': price_history,
            'high': price_history,
            'low': price_history,
            'close': price_history,
            'volume': [1000000] * 100
        })

        # Calculate features
        features = self.predictor.prepare_features(ohlcv)
        feature_stds = np.std(features, axis=0)

        print("\n=== Features from Realistic Data ===")
        print(f"Feature matrix shape: {features.shape}")
        print(f"\nFeature standard deviations:")
        for i, std in enumerate(feature_stds):
            print(f"  Feature {i}: {std:.6f}")

        # At least half of features should have meaningful variation
        varying_features = np.sum(feature_stds > 0.01)
        print(f"\nFeatures with variation (std > 0.01): {varying_features}/10")

        assert varying_features >= 5, \
            f"At least 5 features should have meaningful variation, got {varying_features}"

    def test_realistic_vs_flat_data_comparison(self):
        """Test: Compare realistic varying data vs flat data."""
        # Generate realistic-looking price data
        np.random.seed(42)
        base_price = 100
        realistic_data = []
        price = base_price

        for _ in range(100):
            # Random walk with drift
            change_pct = np.random.normal(0.001, 0.02)  # 0.1% drift, 2% volatility
            price *= (1 + change_pct)
            realistic_data.append(price)

        # Compare with flat data
        flat_data = [100] * 100

        result_realistic = self.predictor.predict(realistic_data)
        result_flat = self.predictor.predict(flat_data)

        print("\n=== Realistic vs Flat Data ===")
        print(f"\nRealistic Data:")
        print(f"  Range: {min(realistic_data):.2f} - {max(realistic_data):.2f}")
        print(f"  Std Dev: {np.std(realistic_data):.2f}")
        print(f"  Prediction: {result_realistic['prediction']:.4f} -> {result_realistic['signal']}")

        print(f"\nFlat Data:")
        print(f"  Range: {min(flat_data):.2f} - {max(flat_data):.2f}")
        print(f"  Std Dev: {np.std(flat_data):.2f}")
        print(f"  Prediction: {result_flat['prediction']:.4f} -> {result_flat['signal']}")

        # Verify realistic data has variation
        assert np.std(realistic_data) > 0, "Realistic data should have variation"
        assert np.std(flat_data) == 0, "Flat data should have no variation"


class TestDemoModeSimulation:
    """Test the actual demo mode data generation."""

    def test_demo_generates_random_prices(self):
        """Test: Verify demo mode generates random prices each cycle."""
        import random
        random.seed(42)

        # Simulate demo mode data generation
        symbols = ["BTC/USDT", "ETH/USDT"]
        cycles = 3
        all_prices = []

        for cycle in range(cycles):
            cycle_prices = []
            for symbol in symbols:
                base_price = 100 + random.uniform(-20, 20)
                cycle_prices.append(base_price)
            all_prices.append(cycle_prices)

        print("\n=== Demo Mode Price Generation ===")
        for i, prices in enumerate(all_prices, 1):
            print(f"Cycle {i}: {prices}")

        # Verify prices are different across cycles
        flat_prices = [p for cycle in all_prices for p in cycle]
        unique_prices = len(set(flat_prices))

        assert unique_prices > 1, "Demo should generate varying prices across cycles"
        print(f"\nUnique prices across {cycles} cycles: {unique_prices}/{len(flat_prices)}")

    def test_problem_each_symbol_uses_flat_history(self):
        """Test: Demonstrate that each symbol gets flat price history."""
        current_prices = [95.5, 103.2, 88.7, 110.3, 102.1]  # 5 random prices

        print("\n=== The Flat Data Problem ===")
        print("What demo mode does for each symbol:\n")

        for i, price in enumerate(current_prices, 1):
            # This is what market_analyzer.py line 267 does
            price_history = [price] * 100

            print(f"Symbol {i} (current price: {price:.2f})")
            print(f"  Input to ML: [{price:.2f}, {price:.2f}, {price:.2f}, ..., {price:.2f}]")
            print(f"  All 100 values identical: {all(p == price for p in price_history)}")
            print()

        print("[PROBLEM] Each symbol gets a flat price history!")
        print("   The model sees no price movement, no trends, no volatility.")
        print("   Result: All predictions are neutral (~50% -> HOLD)")


class TestModelCapability:
    """Test that the model CAN produce different signals with proper data."""

    def setup_method(self):
        """Set up test fixtures."""
        self.predictor = TradingPredictor()

    @pytest.mark.skipif(not os.path.exists("data/btcusdt_1h_365d.csv"),
                        reason="Real BTC data not available")
    def test_model_with_real_bitcoin_data(self):
        """Test: Model with real Bitcoin historical data."""
        df = pd.read_csv("data/btcusdt_1h_365d.csv")

        # Test different time periods
        test_periods = [
            ("Recent", df['close'].tail(100).tolist()),
            ("Middle", df['close'].iloc[4000:4100].tolist()),
            ("Early", df['close'].head(100).tolist()),
        ]

        print("\n=== Model with Real Bitcoin Data ===")
        for name, prices in test_periods:
            result = self.predictor.predict(prices)
            print(f"\n{name} period:")
            print(f"  Price range: {min(prices):.2f} - {max(prices):.2f}")
            print(f"  Std dev: {np.std(prices):.2f}")
            print(f"  Prediction: {result['prediction']:.4f} -> {result['signal']}")
            print(f"  Confidence: {result['confidence']:.4f}")

    def test_extreme_scenarios(self):
        """Test: Model behavior with extreme price movements."""
        test_cases = [
            ("Sharp Uptrend", [100 + i * 2 for i in range(100)]),  # +200% gain
            ("Sharp Downtrend", [200 - i * 2 for i in range(100)]),  # -100% loss
            ("High Volatility", [100 + ((-1) ** i) * 20 for i in range(100)]),  # Wild swings
            ("Slow Uptrend", [100 + i * 0.1 for i in range(100)]),  # +10% gain
        ]

        print("\n=== Extreme Scenario Tests ===")
        for name, prices in test_cases:
            result = self.predictor.predict(prices)
            print(f"\n{name}:")
            print(f"  Start: {prices[0]:.2f}, End: {prices[-1]:.2f}")
            print(f"  Change: {((prices[-1] / prices[0]) - 1) * 100:+.1f}%")
            print(f"  Prediction: {result['prediction']:.4f} -> {result['signal']}")
            print(f"  Confidence: {result['confidence']:.4f}")


if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v", "-s"])

# Changelog

All notable changes to the Apex project.

## [Unreleased]

### Fixed
- Demo mode flat data bug - now generates realistic price history for ML model

### Changed
- Updated documentation to remove marketing hype
- Clarified ML model capabilities (52.81% accuracy)

---

## [1.0.1] - 2026-01-07

### Added
- LSTM neural network training pipeline
- ML model integration in trading logic
- GPU-accelerated training support (CUDA)
- Hybrid strategy (ML + technical indicators)

### Performance
- Test accuracy: 52.81%
- Training data: 8,760 hours (1 year of BTC/USDT)
- Training time: ~10 minutes (1520 epochs)
- Model size: 841KB

### Technical
- 2-layer LSTM, 128 hidden units
- 214,145 parameters
- Learning rate: 1e-5
- Batch size: 64

---

## [1.0.0] - 2026-01-06

### Added
- Core trading system architecture
- Binance API integration (spot & futures)
- Technical indicators (RSI, MACD, Bollinger Bands, SMA/EMA)
- Grid trading strategies
- Demo mode for testing
- Test suite (41 tests)

### Infrastructure
- Type hints throughout
- Code quality tools (Black, Flake8, MyPy)
- Pre-commit hooks
- Clean architecture patterns

---

## [0.1.0] - 2025-07-12

### Initial Release
- Basic trading bot structure
- Exchange adapter framework
- Market analysis module
- Strategy engine
- Documentation

---

## License

MIT License - See LICENSE file for details.

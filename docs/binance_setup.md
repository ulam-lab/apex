# Binance API Setup Guide

This guide explains how to configure Binance API keys for the Apex trading bot.

## 🔑 Getting Binance API Keys

### 1. Create Binance Account
1. Go to [Binance.com](https://www.binance.com)
2. Create an account and complete verification
3. Enable 2FA for security

### 2. Generate API Keys

#### For Mainnet (Real Trading)
1. Log in to your Binance account
2. Go to **API Management** in your account settings
3. Click **Create API**
4. Set permissions:
   - ✅ **Enable Reading** (required)
   - ✅ **Enable Spot & Margin Trading** (required)
   - ❌ **Enable Futures** (not needed for grid trading)
   - ❌ **Enable Withdrawals** (disable for security)
5. Complete security verification
6. Save your **API Key** and **Secret Key**

#### For Testnet (Safe Testing)
1. Go to [Binance Testnet](https://testnet.binance.vision/)
2. Log in with your GitHub account
3. Create a new API key
4. Save your **Testnet API Key** and **Testnet Secret Key**

## ⚙️ Configuration

### 1. Create .env File
Create a `.env` file in the project root directory:

```bash
# Binance API Configuration
# Replace with your actual Binance API keys

# Binance API Keys (Mainnet) - WARNING: Use real money!
BINANCE_API_KEY=your_binance_api_key_here
BINANCE_SECRET_KEY=your_binance_secret_key_here

# Binance Testnet API Keys (for testing) - SAFE to use
BINANCE_TESTNET_API_KEY=your_binance_testnet_api_key_here
BINANCE_TESTNET_SECRET_KEY=your_binance_testnet_secret_key_here

# Trading Configuration
TRADING_SYMBOL=BTC/USDT
INITIAL_CAPITAL=100.0
GRID_LEVELS=10
GRID_SPACING=0.02

# Demo Configuration
DEMO_DURATION_MINUTES=30
DEMO_MODE=true

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=trading_bot.log
```

### 2. Security Best Practices

#### API Key Security
- **Never share your API keys** with anyone
- **Never commit** your `.env` file to version control
- **Use testnet keys** for development and testing
- **Enable IP restrictions** on your API keys
- **Set minimal permissions** (only what's needed)

#### File Security
- The `.env` file is already in `.gitignore`
- Keep your `.env` file secure and backed up
- Use different keys for different environments

## 🚀 Usage

### Demo Mode (Recommended for Testing)
```bash
# Run with testnet keys (safe)
python src/demo_grid_trading.py
```

### Live Mode (Use with Caution)
```bash
# Only use with mainnet keys when ready
# WARNING: This will use real money!
python src/demo_grid_trading.py
```

## 🔧 Configuration Options

### Trading Parameters
- `TRADING_SYMBOL`: Trading pair (e.g., BTC/USDT, ETH/USDT)
- `INITIAL_CAPITAL`: Starting capital in USDT
- `GRID_LEVELS`: Number of grid levels (5-20 recommended)
- `GRID_SPACING`: Grid spacing as percentage (0.01-0.05 recommended)

### Demo Parameters
- `DEMO_DURATION_MINUTES`: How long to run the demo
- `DEMO_MODE`: Whether to use demo mode (true/false)

### Logging Parameters
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `LOG_FILE`: Log file name

## 🛠️ Troubleshooting

### Common Issues

#### 1. "API Keys not configured"
**Solution**: Make sure your `.env` file exists and contains valid API keys.

#### 2. "Invalid API key"
**Solution**:
- Check that your API key is correct
- Ensure you're using the right keys (mainnet vs testnet)
- Verify API key permissions

#### 3. "IP not whitelisted"
**Solution**:
- Add your current IP to the API key whitelist
- Or temporarily disable IP restrictions for testing

#### 4. "Insufficient balance"
**Solution**:
- Add funds to your Binance account
- Reduce `INITIAL_CAPITAL` in configuration
- Use testnet for testing (free test funds)

### Testing Your Configuration

```python
from config import validate_binance_config, get_binance_keys

# Test testnet configuration
testnet_valid = validate_binance_config(use_testnet=True)
print(f"Testnet keys valid: {testnet_valid}")

# Test mainnet configuration
mainnet_valid = validate_binance_config(use_testnet=False)
print(f"Mainnet keys valid: {mainnet_valid}")

# Get keys
api_key, secret_key = get_binance_keys(use_testnet=True)
print(f"API Key configured: {api_key is not None}")
```

## 📊 Grid Trading Strategy

The bot uses a **Grid Trading** strategy:

1. **Grid Setup**: Creates buy/sell orders at regular price intervals
2. **Market Monitoring**: Continuously monitors price movements
3. **Order Execution**: Automatically executes trades when price hits grid levels
4. **Rebalancing**: Recreates orders after trades to maintain the grid

### Example Grid
```
Current Price: $50,000
Grid Levels: 5
Grid Spacing: 2%

Buy Orders:
- Level 1: $49,000 (2% below)
- Level 2: $48,020 (4% below)
- Level 3: $47,060 (6% below)
- Level 4: $46,119 (8% below)
- Level 5: $45,197 (10% below)

Sell Orders:
- Level 1: $51,000 (2% above)
- Level 2: $52,020 (4% above)
- Level 3: $53,060 (6% above)
- Level 4: $54,119 (8% above)
- Level 5: $55,197 (10% above)
```

## ⚠️ Risk Warning

- **Cryptocurrency trading is highly risky**
- **Never invest more than you can afford to lose**
- **Start with small amounts and testnet**
- **Monitor your bot regularly**
- **Have an emergency stop plan**

## 📞 Support

If you encounter issues:
1. Check the logs in `grid_trading_demo.log`
2. Verify your API key configuration
3. Test with testnet first
4. Review the troubleshooting section above

# Przewodnik Konfiguracji Apex

## 📁 Plik .env

Stwórz plik `.env` w głównym katalogu projektu z następującą zawartością:

```env
# ========================================
# BINANCE API CONFIGURATION
# ========================================

# Production API Keys (for live trading)
BINANCE_API_KEY=your_binance_api_key_here
BINANCE_SECRET_KEY=your_binance_secret_key_here

# Testnet API Keys (for testing)
BINANCE_TESTNET_API_KEY=your_binance_testnet_api_key_here
BINANCE_TESTNET_SECRET_KEY=your_binance_testnet_secret_key_here

# Environment Configuration
USE_TESTNET=true  # Set to 'false' for production, 'true' for testnet
DEMO_MODE=true    # Set to 'false' for live trading

# ========================================
# TRADING CONFIGURATION
# ========================================

TRADING_SYMBOL=BTC/USDT
INITIAL_CAPITAL=1000.0
GRID_LEVELS=10
GRID_SPACING=0.02

# ========================================
# FUTURES CONFIGURATION
# ========================================

LEVERAGE=1        # 1x leverage (no leverage)
MARGIN_MODE=cross # 'cross' or 'isolated'

# ========================================
# DEMO CONFIGURATION
# ========================================

DEMO_DURATION_MINUTES=30

# ========================================
# LOGGING CONFIGURATION
# ========================================

LOG_LEVEL=INFO
LOG_FILE=trading_bot.log
```

## 🔧 Kluczowe Zmienne

### USE_TESTNET
- **`true`** - Używa testnet Binance (bezpieczne testowanie)
- **`false`** - Używa produkcji Binance (prawdziwe pieniądze)

### BINANCE API Keys
- **Production keys** - dla prawdziwego tradingu
- **Testnet keys** - dla testowania (darmowe)

## 🚀 Jak Użyć

### 1. Testnet (Zalecane dla początkujących)
```env
USE_TESTNET=true
BINANCE_TESTNET_API_KEY=your_testnet_key
BINANCE_TESTNET_SECRET_KEY=your_testnet_secret
```

### 2. Produkcja (Tylko dla zaawansowanych)
```env
USE_TESTNET=false
BINANCE_API_KEY=your_production_key
BINANCE_SECRET_KEY=your_production_secret
```

## 📊 Automatyczna Konfiguracja

System automatycznie:
1. **Wczytuje** ustawienia z `.env`
2. **Wybiera** odpowiednie klucze API
3. **Używa** właściwego środowiska (testnet/produkcja)

### Przykład w kodzie:
```python
from config import get_binance_keys

# Automatycznie używa USE_TESTNET z .env
api_key, secret_key = get_binance_keys(use_testnet=None)

# Lub wymusza konkretne środowisko
api_key, secret_key = get_binance_keys(use_testnet=True)   # Testnet
api_key, secret_key = get_binance_keys(use_testnet=False)  # Produkcja
```

## 🔒 Bezpieczeństwo

### ✅ DO
- Używaj testnet do nauki
- Trzymaj klucze w `.env` (nie w kodzie)
- Dodaj `.env` do `.gitignore`

### ❌ NIE RÓB
- Nie udostępniaj kluczy API
- Nie commituj `.env` do git
- Nie używaj produkcji bez testowania

## 🎯 Przykłady Konfiguracji

### Dla Testowania
```env
USE_TESTNET=true
DEMO_MODE=true
INITIAL_CAPITAL=1000.0
LEVERAGE=1
```

### Dla Produkcji
```env
USE_TESTNET=false
DEMO_MODE=false
INITIAL_CAPITAL=100.0
LEVERAGE=1
```

### Dla Grid Trading
```env
GRID_LEVELS=20
GRID_SPACING=0.015
MARGIN_MODE=cross
```

## 🔍 Debugowanie

### Sprawdź konfigurację:
```python
from config import get_config

config = get_config()
print(f"Testnet: {config.binance.use_testnet}")
print(f"Demo mode: {config.demo.demo_mode}")
print(f"Symbol: {config.trading.symbol}")
```

### Waliduj klucze:
```python
from config import validate_binance_config

if validate_binance_config():
    print("✅ Konfiguracja poprawna")
else:
    print("❌ Błąd konfiguracji")
```

## 📝 Uwagi

1. **Testnet** - Bezpieczne środowisko do nauki
2. **Produkcja** - Prawdziwe pieniądze, używaj ostrożnie
3. **Klucze API** - Zawsze ogranicz uprawnienia
4. **Backup** - Zapisuj konfigurację w bezpiecznym miejscu

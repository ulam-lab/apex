# Contributing to Apex

Dzięki za zainteresowanie projektem Apex! 🚀

Ten dokument zawiera wytyczne dotyczące contribuowania do projektu.

---

## 📋 Spis treści

- [Kod postępowania](#-kod-postępowania)
- [Jak mogę pomóc?](#-jak-mogę-pomóc)
- [Proces developmentu](#-proces-developmentu)
- [Konfiguracja środowiska](#-konfiguracja-środowiska)
- [Standardy kodu](#-standardy-kodu)
- [Proces zgłaszania Pull Requestów](#-proces-zgłaszania-pull-requestów)
- [Zgłaszanie błędów](#-zgłaszanie-błędów)
- [Propozycje nowych funkcji](#-propozycje-nowych-funkcji)

---

## 📜 Kod postępowania

### Nasze wartości

- **Szacunek** - Traktuj wszystkich z szacunkiem i profesjonalizmem
- **Współpraca** - Pracujemy razem, aby osiągnąć cele
- **Jakość** - Dążymy do wysokiej jakości kodu
- **Uczciwość** - Dokumentacja musi odzwierciedlać rzeczywisty stan projektu
- **Bezpieczeństwo** - Nigdy nie commituj sekretów ani API keys

### Niedozwolone zachowania

- ❌ Harassment lub obraźliwe komentarze
- ❌ Commitowanie sekretów, API keys, credentials
- ❌ Niszczące operacje bez uzasadnienia
- ❌ Spam lub trolling
- ❌ Naruszanie licencji lub praw autorskich

---

## 🤔 Jak mogę pomóc?

### Dla początkujących

- 📖 Poprawianie dokumentacji
- 🐛 Zgłaszanie błędów
- ✅ Pisanie testów
- 🧹 Refactoring kodu
- 🌍 Tłumaczenia

### Dla zaawansowanych

- 🚀 Implementacja nowych funkcji
- 🧠 Rozwój modeli ML
- 📊 Nowe strategie tradingowe
- 🔧 Optymalizacja wydajności
- 🏗️ Architektura systemu

### Priorytetowe obszary (Stan: 2026-01-04)

1. **ML Models** - Wytrenowanie pierwszych modeli (LSTM, CNN)
2. **Backtesting** - Dokończenie silnika backtestingu
3. **Logging** - Centralized logging infrastructure
4. **Testing** - Zwiększenie coverage do 85%+
5. **Multi-exchange** - Dodanie Bybit lub OKX

---

## 🔄 Proces developmentu

### 1. Fork repozytorium

```bash
# Fork przez GitHub UI, następnie:
git clone https://github.com/TWOJE_USERNAME/apex.git
cd apex
git remote add upstream https://github.com/ulam-lab/apex.git
```

### 2. Utwórz branch

```bash
# Aktualizuj main
git checkout main
git pull upstream main

# Utwórz feature branch
git checkout -b feature/nazwa-funkcji

# Lub bugfix branch
git checkout -b bugfix/nazwa-buga
```

### 3. Wprowadź zmiany

- Pisz czysty, czytelny kod
- Dodaj testy dla nowych funkcji
- Aktualizuj dokumentację
- Commituj często z sensownymi wiadomościami

### 4. Testuj lokalnie

```bash
# Uruchom wszystkie testy
pytest

# Coverage report
pytest --cov=src --cov-report=term --cov-report=html

# Quality checks
black src/ tests/
flake8 src/ tests/
mypy src/

# Lub wszystko naraz
pre-commit run --all-files
```

### 5. Push i Pull Request

```bash
git push origin feature/nazwa-funkcji
```

Następnie utwórz Pull Request przez GitHub UI.

---

## ⚙️ Konfiguracja środowiska

### Wymagania

- Python 3.12+
- NVIDIA GPU z CUDA 12.1+ (opcjonalnie, dla ML)
- Git
- pip

### Setup krok po kroku

```bash
# 1. Clone repo
git clone <your-fork-url>
cd apex

# 2. Virtual environment
python -m venv .venv

# Windows
.\.venv\Scripts\Activate.ps1

# Linux/macOS
source .venv/bin/activate

# 3. Zainstaluj dependencies
pip install -r requirements.txt

# 4. Zainstaluj pre-commit hooks
pre-commit install

# 5. Skonfiguruj environment
cp env.sample .env
# Edytuj .env z testnet API keys

# 6. Uruchom testy
pytest

# 7. Zweryfikuj GPU (jeśli masz)
python src/ml_frameworks_comparison.py
```

### Weryfikacja instalacji

```bash
# Sprawdź Python version
python --version  # Should be 3.12+

# Sprawdź PyTorch i CUDA (jeśli masz GPU)
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"

# Uruchom testy
pytest -v

# Sprawdź quality tools
black --version
flake8 --version
mypy --version
```

---

## 📏 Standardy kodu

### Python Style Guide

Projekt przestrzega **PEP 8** oraz dodatkowych zasad:

#### 1. Type Hints (WYMAGANE)

```python
# ✅ DOBRZE
def calculate_price(amount: float, leverage: int) -> float:
    return amount * leverage

# ❌ ŹLE
def calculate_price(amount, leverage):
    return amount * leverage
```

#### 2. Docstrings (WYMAGANE dla public API)

```python
# ✅ DOBRZE
def execute_trade(symbol: str, quantity: float) -> dict:
    """
    Execute a trade on the exchange.
    
    Args:
        symbol: Trading pair symbol (e.g., 'BTCUSDT')
        quantity: Amount to trade
        
    Returns:
        dict: Trade execution result with order_id, price, etc.
        
    Raises:
        ExchangeError: If trade execution fails
    """
    pass

# ❌ ŹLE (brak docstringa)
def execute_trade(symbol: str, quantity: float) -> dict:
    pass
```

#### 3. Naming Conventions

```python
# Classes: PascalCase
class TradingBot:
    pass

# Functions/methods: snake_case
def calculate_profit():
    pass

# Constants: UPPER_SNAKE_CASE
MAX_POSITION_SIZE = 1000

# Private methods: _leading_underscore
def _internal_helper():
    pass
```

#### 4. Line Length

- **Maximum 88 characters** (Black default)
- Break long lines sensibly

```python
# ✅ DOBRZE
result = some_function(
    parameter_one="value",
    parameter_two="another_value",
    parameter_three="yet_another_value"
)

# ❌ ŹLE (zbyt długa linia)
result = some_function(parameter_one="value", parameter_two="another_value", parameter_three="yet_another_value")
```

#### 5. Imports

```python
# ✅ DOBRZE - grupowanie: stdlib, third-party, local
import os
import sys
from typing import Optional, List

import pandas as pd
import numpy as np

from src.trading import TradingBot
from src.config import Config

# ❌ ŹLE (brak grupowania)
from src.trading import TradingBot
import os
import pandas as pd
```

### SOLID Principles

Projekt stosuje SOLID:

1. **Single Responsibility** - Jedna klasa = jedna odpowiedzialność
2. **Open/Closed** - Otwarte na rozszerzenia, zamknięte na modyfikacje
3. **Liskov Substitution** - Subklasy muszą być zastępowalne
4. **Interface Segregation** - Małe, specyficzne interfejsy
5. **Dependency Inversion** - Zależności przez abstrakcje

Przykład:

```python
# ✅ DOBRZE - Dependency Inversion
class TradingBot:
    def __init__(self, exchange: BaseExchange):
        self.exchange = exchange  # Depend on abstraction

# ❌ ŹLE - Zależność od konkretnej implementacji
class TradingBot:
    def __init__(self):
        self.exchange = BinanceClient()  # Tight coupling
```

---

## 🧪 Testing Guidelines

### Struktura testów

```
tests/
├── test_main.py           # Main module tests
├── test_trading.py        # Trading system tests
├── test_strategies.py     # Strategy tests (do utworzenia)
└── test_ml_models.py      # ML model tests (do utworzenia)
```

### Pisanie testów

```python
import pytest
from src.trading_bot import TradingBot

def test_trading_bot_initialization():
    """Test that TradingBot initializes correctly."""
    bot = TradingBot(initial_capital=1000.0)
    assert bot.capital == 1000.0
    assert bot.positions == {}

def test_trading_bot_invalid_capital():
    """Test that TradingBot raises error for invalid capital."""
    with pytest.raises(ValueError, match="Capital must be positive"):
        TradingBot(initial_capital=-100.0)

@pytest.mark.parametrize("capital,expected", [
    (100.0, 100.0),
    (1000.0, 1000.0),
    (10000.0, 10000.0),
])
def test_trading_bot_various_capitals(capital, expected):
    """Test TradingBot with various capital amounts."""
    bot = TradingBot(initial_capital=capital)
    assert bot.capital == expected
```

### Uruchamianie testów

```bash
# Wszystkie testy
pytest

# Verbose mode
pytest -v

# Konkretny plik
pytest tests/test_trading.py

# Konkretny test
pytest tests/test_trading.py::test_trading_bot_initialization

# Z coverage
pytest --cov=src --cov-report=term --cov-report=html

# Zatrzymaj się na pierwszym błędzie
pytest -x

# Pokaż print statements
pytest -s
```

### Coverage Requirements

- **Minimum:** 70% overall coverage
- **Target:** 85% coverage
- **Critical modules:** 90%+ coverage (exchanges, strategies)

---

## 🔍 Code Review Process

### Przed submitem PR

- [ ] Kod działa lokalnie
- [ ] Wszystkie testy przechodzą (`pytest`)
- [ ] Coverage nie spadł (`pytest --cov`)
- [ ] Black formatting (`black src/ tests/`)
- [ ] Flake8 linting (`flake8 src/ tests/`)
- [ ] MyPy type checking (`mypy src/`)
- [ ] Pre-commit hooks przeszły (`pre-commit run --all-files`)
- [ ] Dokumentacja zaktualizowana
- [ ] CHANGELOG.md zaktualizowany (dla większych zmian)

### Co sprawdzamy w review

1. **Funkcjonalność** - Czy kod robi to co powinien?
2. **Testy** - Czy są testy dla nowych funkcji?
3. **Dokumentacja** - Czy jest aktualna?
4. **Code quality** - Czy przestrzega standardów?
5. **Performance** - Czy nie wprowadza regresji wydajności?
6. **Security** - Czy nie wprowadza luk bezpieczeństwa?
7. **Architecture** - Czy pasuje do istniejącej architektury?

---

## 📝 Commit Message Guidelines

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: Nowa funkcja
- `fix`: Bugfix
- `docs`: Zmiany w dokumentacji
- `style`: Formatowanie (bez zmian w logice)
- `refactor`: Refactoring kodu
- `test`: Dodanie/modyfikacja testów
- `chore`: Maintenance (dependencies, config)
- `perf`: Performance improvements

### Przykłady

```bash
# Dobry commit message
feat(trading): add support for Bybit exchange

Implemented BinanceClient adapter following existing pattern.
Includes tests and documentation updates.

Closes #123

# Inny dobry przykład
fix(strategies): correct grid spacing calculation

Grid spacing was using wrong formula causing incorrect order placement.
Updated calculation and added test case.

Fixes #456

# Prosty fix
docs: update README with current project status
```

### Zasady

- ✅ Używaj imperative mood ("add" nie "added")
- ✅ Pierwsza linia max 72 znaki
- ✅ Oddziel subject od body pustą linią
- ✅ Wyjaśnij "dlaczego", nie tylko "co"
- ✅ Referencje do issues (#123)

---

## 🐛 Zgłaszanie błędów

### Przed zgłoszeniem

1. Sprawdź [existing issues](https://github.com/ulam-lab/apex/issues)
2. Zaktualizuj do najnowszej wersji
3. Sprawdź czy problem występuje w środowisku testowym

### Issue Template

```markdown
## Opis błędu
Krótki opis co nie działa.

## Kroki do reprodukcji
1. Uruchom '...'
2. Wykonaj '...'
3. Zobacz błąd '...'

## Oczekiwane zachowanie
Co powinno się stać?

## Rzeczywiste zachowanie
Co się dzieje?

## Environment
- OS: [e.g., Windows 11, Ubuntu 22.04]
- Python version: [e.g., 3.12.1]
- Apex version: [e.g., commit hash]
- GPU: [e.g., RTX series, none]

## Dodatkowy kontekst
Logi, screenshots, etc.

## Możliwe rozwiązanie
(Opcjonalnie) Twoje sugestie
```

---

## 💡 Propozycje nowych funkcji

### Feature Request Template

```markdown
## Feature Description
Co chcesz dodać?

## Problem It Solves
Jaki problem to rozwiązuje?

## Proposed Solution
Jak to powinno działać?

## Alternatives Considered
Jakie inne rozwiązania rozważałeś?

## Additional Context
Mockupy, przykłady z innych projektów, etc.

## Implementation Complexity
- [ ] Easy (< 1 day)
- [ ] Medium (1-3 days)
- [ ] Hard (> 3 days)

## Related Issues
#123, #456
```

---

## 🔒 Security Guidelines

### NIGDY nie commituj

- ❌ API keys
- ❌ Secret keys
- ❌ Passwords
- ❌ Private keys (.pem, .key)
- ❌ `.env` files with real credentials
- ❌ Database credentials
- ❌ Personal data

### Jeśli przypadkowo zacommitowałeś secret

1. **Natychmiast zresetuj secret** (wygeneruj nowy API key)
2. Usuń z historii git (użyj `git filter-branch` lub BFG)
3. Force push (jeśli nie pushowałeś publicznie)
4. Zgłoś do maintainera jeśli już jest public

### Best practices

- ✅ Używaj `env.sample` jako template
- ✅ Dodaj `.env` do `.gitignore`
- ✅ Używaj testnet keys do developmentu
- ✅ Waliduj input
- ✅ Obsługuj błędy bezpiecznie (nie leakuj detali)

---

## 📚 Dodatkowe zasoby

### Dokumentacja projektu

- [Architecture](docs/architecture.md) - Architektura systemu
- [Binance Setup](docs/binance_setup.md) - Konfiguracja API
- [Technical Audit](project_technical_truth_audit.md) - Analiza techniczna

### External Resources

- [PEP 8](https://www.python.org/dev/peps/pep-0008/) - Python Style Guide
- [PEP 484](https://www.python.org/dev/peps/pep-0484/) - Type Hints
- [Binance API Docs](https://binance-docs.github.io/apidocs/) - Binance API
- [PyTorch Docs](https://pytorch.org/docs/) - PyTorch documentation

---

## ❓ Pytania?

Jeśli masz pytania:

1. Sprawdź [dokumentację](docs/)
2. Szukaj w [existing issues](https://github.com/ulam-lab/apex/issues)
3. Otwórz [GitHub Discussion](https://github.com/ulam-lab/apex/discussions)
4. Zadaj pytanie w issue (użyj label `question`)

---

## 🙏 Podziękowania

Dziękujemy za wkład w rozwój projektu Apex! Każdy contribution, czy to bugfix, nowa funkcja, czy poprawa dokumentacji, jest ceniony. 🚀

**Happy Coding!** 💻✨

---

*Last updated: 2026-01-04*


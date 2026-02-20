# Testing Guide

This covers how to test the bot — from quick manual checks to writing proper unit tests.

## Quick Manual Tests

Make sure your `.env` is configured and dependencies are installed first.

### Validation (no API needed)

```bash
# Run the built-in validation demos
python examples.py
```

This tests symbol, quantity, price, and order type validation without making any API calls.

### Order Placement (requires API keys)

```bash
# Market buy
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.002

# Limit buy (will sit as open order if price is below market)
python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.002 --price 30000

# Stop-market
python main.py --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.002 --stop-price 63000
```

### Validation Errors (should fail cleanly)

```bash
# Symbol too short
python main.py --symbol BTC --side BUY --type MARKET --qty 0.001
# → ❌ VALIDATION ERROR

# Missing price for LIMIT
python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.001
# → ❌ VALIDATION ERROR

# Quantity too small
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.00001
# → ❌ VALIDATION ERROR

# Notional too low
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
# → ❌ ORDER REJECTED — suggests a minimum quantity
```

### Logs

After any run, check the log files:

```powershell
# View latest log
Get-Content (Get-ChildItem logs/ | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName -Tail 30
```

## Unit Tests

The project doesn't include a `tests/` directory yet, but here's how you'd write tests using `pytest`. These test the validation and order service logic without hitting the API.

### Validation Tests

```python
# tests/test_validation.py
from trading_bot.validation import InputValidator

def test_valid_symbol():
    valid, msg = InputValidator.validate_symbol("BTCUSDT")
    assert valid is True

def test_symbol_too_short():
    valid, msg = InputValidator.validate_symbol("BTC")
    assert valid is False
    assert "length" in msg.lower()

def test_symbol_wrong_suffix():
    valid, msg = InputValidator.validate_symbol("BTCUSD")
    assert valid is False

def test_valid_quantity():
    valid, msg = InputValidator.validate_quantity("0.001")
    assert valid is True

def test_quantity_too_small():
    valid, msg = InputValidator.validate_quantity("0.00001")
    assert valid is False

def test_valid_price():
    valid, msg = InputValidator.validate_price("65000")
    assert valid is True

def test_invalid_side():
    valid, msg = InputValidator.validate_side("HOLD")
    assert valid is False

def test_case_insensitive():
    valid, _ = InputValidator.validate_symbol("btcusdt")
    assert valid is True
    valid, _ = InputValidator.validate_side("buy")
    assert valid is True
```

### Order Service Tests

```python
# tests/test_order_service.py
from decimal import Decimal
from unittest.mock import Mock
from trading_bot.order_service import OrderService, OrderRequest

def test_market_order_validation_passes():
    service = OrderService(Mock())
    request = OrderRequest(
        symbol="BTCUSDT", side="BUY",
        order_type="MARKET", quantity=Decimal("0.001")
    )
    valid, msg, errors = service.validate_order_request(request)
    assert valid is True

def test_limit_order_needs_price():
    service = OrderService(Mock())
    request = OrderRequest(
        symbol="BTCUSDT", side="BUY",
        order_type="LIMIT", quantity=Decimal("0.001")
    )
    valid, msg, errors = service.validate_order_request(request)
    assert valid is False
    assert any("Price" in e for e in errors)

def test_stop_market_needs_stop_price():
    service = OrderService(Mock())
    request = OrderRequest(
        symbol="BTCUSDT", side="BUY",
        order_type="STOP_MARKET", quantity=Decimal("0.001")
    )
    valid, msg, errors = service.validate_order_request(request)
    assert valid is False
    assert any("Stop Price" in e for e in errors)

def test_invalid_symbol_caught():
    service = OrderService(Mock())
    request = OrderRequest(
        symbol="BTC", side="BUY",
        order_type="MARKET", quantity=Decimal("0.001")
    )
    valid, msg, errors = service.validate_order_request(request)
    assert valid is False
```

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

## Manual Testing Checklist

Use this when doing a full round of testing:

- [ ] `.env` configured with valid testnet keys
- [ ] `python examples.py` runs without errors
- [ ] Market order → status FILLED
- [ ] Limit order → status NEW (if price is away from market)
- [ ] Stop-market order → status PENDING_TRIGGER
- [ ] Invalid symbol → clean validation error
- [ ] Missing price for LIMIT → clean validation error
- [ ] Low notional → rejection with suggested quantity
- [ ] Log file created in `logs/`
- [ ] `--verbose` flag shows more detail

---

**Last Updated**: 2026-02-20

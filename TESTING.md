# Testing and Validation Guide

## Overview

This guide provides comprehensive testing strategies for the Binance Futures Trading Bot.

## Test Categories

### 1. Unit Tests - Input Validation

Test the `InputValidator` class in isolation.

```python
# test_validation.py
import pytest
from decimal import Decimal
from trading_bot.validation import InputValidator

class TestSymbolValidation:
    def test_valid_symbol(self):
        is_valid, msg = InputValidator.validate_symbol("BTCUSDT")
        assert is_valid is True
        assert msg == ""
    
    def test_symbol_too_short(self):
        is_valid, msg = InputValidator.validate_symbol("BTC")
        assert is_valid is False
        assert "length" in msg.lower()
    
    def test_symbol_wrong_suffix(self):
        is_valid, msg = InputValidator.validate_symbol("BTCUSD")
        assert is_valid is False
        assert "end with" in msg.lower()
    
    def test_symbol_non_alphanumeric(self):
        is_valid, msg = InputValidator.validate_symbol("BTC-USDT")
        assert is_valid is False
        assert "alphanumeric" in msg.lower()
    
    def test_symbol_case_insensitive(self):
        is_valid, msg = InputValidator.validate_symbol("btcusdt")
        assert is_valid is True

class TestQuantityValidation:
    def test_valid_quantity(self):
        is_valid, msg = InputValidator.validate_quantity("0.001")
        assert is_valid is True
    
    def test_quantity_too_small(self):
        is_valid, msg = InputValidator.validate_quantity("0.00001")
        assert is_valid is False
        assert "least" in msg.lower()
    
    def test_quantity_non_numeric(self):
        is_valid, msg = InputValidator.validate_quantity("abc")
        assert is_valid is False
        assert "valid number" in msg.lower()
    
    def test_quantity_decimal_string(self):
        is_valid, msg = InputValidator.validate_quantity("1.5")
        assert is_valid is True

class TestPriceValidation:
    def test_valid_price(self):
        is_valid, msg = InputValidator.validate_price("65000")
        assert is_valid is True
    
    def test_price_zero(self):
        is_valid, msg = InputValidator.validate_price("0")
        assert is_valid is False
    
    def test_price_negative(self):
        is_valid, msg = InputValidator.validate_price("-100")
        assert is_valid is False
    
    def test_price_decimal(self):
        is_valid, msg = InputValidator.validate_price("65000.50")
        assert is_valid is True

class TestSideValidation:
    def test_valid_buy(self):
        is_valid, msg = InputValidator.validate_side("BUY")
        assert is_valid is True
    
    def test_valid_sell(self):
        is_valid, msg = InputValidator.validate_side("SELL")
        assert is_valid is True
    
    def test_invalid_side(self):
        is_valid, msg = InputValidator.validate_side("HOLD")
        assert is_valid is False
        assert "BUY" in msg and "SELL" in msg
    
    def test_side_case_insensitive(self):
        is_valid, msg = InputValidator.validate_side("buy")
        assert is_valid is True

class TestOrderTypeValidation:
    def test_valid_market(self):
        is_valid, msg = InputValidator.validate_order_type("MARKET")
        assert is_valid is True
    
    def test_valid_limit(self):
        is_valid, msg = InputValidator.validate_order_type("LIMIT")
        assert is_valid is True
    
    def test_valid_stop_market(self):
        is_valid, msg = InputValidator.validate_order_type("STOP_MARKET")
        assert is_valid is True
    
    def test_invalid_order_type(self):
        is_valid, msg = InputValidator.validate_order_type("INVALID")
        assert is_valid is False
```

### 2. Unit Tests - Order Service

Test the `OrderService` class.

```python
# test_order_service.py
import pytest
from decimal import Decimal
from unittest.mock import Mock, patch
from trading_bot.order_service import OrderService, OrderRequest

class TestOrderValidation:
    def test_validate_market_order_valid(self):
        service = OrderService(Mock())
        request = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=Decimal("0.001")
        )
        is_valid, msg, errors = service.validate_order_request(request)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_limit_order_missing_price(self):
        service = OrderService(Mock())
        request = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity=Decimal("0.001"),
            price=None
        )
        is_valid, msg, errors = service.validate_order_request(request)
        assert is_valid is False
        assert any("Price" in e for e in errors)
    
    def test_validate_stop_market_missing_stop_price(self):
        service = OrderService(Mock())
        request = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="STOP_MARKET",
            quantity=Decimal("0.001"),
            stop_price=None
        )
        is_valid, msg, errors = service.validate_order_request(request)
        assert is_valid is False
        assert any("Stop Price" in e for e in errors)
    
    def test_validate_invalid_symbol(self):
        service = OrderService(Mock())
        request = OrderRequest(
            symbol="BTC",
            side="BUY",
            order_type="MARKET",
            quantity=Decimal("0.001")
        )
        is_valid, msg, errors = service.validate_order_request(request)
        assert is_valid is False
        assert any("Symbol" in e for e in errors)

class TestOrderFormatting:
    def test_format_market_order(self):
        service = OrderService(Mock())
        request = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=Decimal("0.001")
        )
        formatted = service.format_order_request(request)
        assert "BTCUSDT" in formatted
        assert "BUY" in formatted
        assert "MARKET" in formatted
        assert "0.001" in formatted
    
    def test_format_limit_order_includes_price(self):
        service = OrderService(Mock())
        request = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity=Decimal("0.001"),
            price=Decimal("65000")
        )
        formatted = service.format_order_request(request)
        assert "65000" in formatted
        assert "Price" in formatted
```

### 3. Integration Tests

Test components working together.

```python
# test_integration.py
import pytest
from decimal import Decimal
from unittest.mock import patch, MagicMock
from trading_bot.api_client import BinanceAPIClient
from trading_bot.order_service import OrderService, OrderRequest

class TestEndToEnd:
    @patch('trading_bot.api_client.requests.Session.request')
    def test_place_market_order_success(self, mock_request):
        # Mock API response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'orderId': 1234567890,
            'symbol': 'BTCUSDT',
            'status': 'FILLED',
            'side': 'BUY',
            'type': 'MARKET',
            'origQty': '0.001',
            'executedQty': '0.001',
            'avgPrice': '65432.10'
        }
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response
        
        # Create service
        client = BinanceAPIClient()
        service = OrderService(client)
        
        # Place order
        request = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=Decimal("0.001")
        )
        
        success, message, response = service.place_order(request)
        
        # Assertions
        assert success is True
        assert response.order_id == 1234567890
        assert response.status == "FILLED"
        assert response.executed_qty == Decimal("0.001")
    
    @patch('trading_bot.api_client.requests.Session.request')
    def test_api_error_handling(self, mock_request):
        # Mock API error
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'code': -1013,
            'msg': 'Invalid quantity'
        }
        mock_response.status_code = 400
        mock_response.raise_for_status.side_effect = Exception("400 Bad Request")
        mock_request.return_value = mock_response
        
        client = BinanceAPIClient()
        service = OrderService(client)
        
        request = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=Decimal("0.001")
        )
        
        success, message, response = service.place_order(request)
        
        assert success is False
```

### 4. CLI Tests

Test command-line interface.

```python
# test_cli.py
import pytest
from trading_bot.cli import TradingBotCLI

class TestArgumentParsing:
    def test_parse_market_order(self):
        cli = TradingBotCLI()
        args = cli.parse_args([
            "--symbol", "BTCUSDT",
            "--side", "BUY",
            "--type", "MARKET",
            "--qty", "0.001"
        ])
        
        assert args.symbol == "BTCUSDT"
        assert args.side == "BUY"
        assert args.order_type == "MARKET"
        assert args.quantity == "0.001"
    
    def test_parse_limit_order(self):
        cli = TradingBotCLI()
        args = cli.parse_args([
            "--symbol", "BTCUSDT",
            "--side", "SELL",
            "--type", "LIMIT",
            "--qty", "1",
            "--price", "65000"
        ])
        
        assert args.symbol == "BTCUSDT"
        assert args.side == "SELL"
        assert args.order_type == "LIMIT"
        assert args.quantity == "1"
        assert args.price == "65000"
    
    def test_missing_required_argument(self):
        cli = TradingBotCLI()
        with pytest.raises(SystemExit):
            cli.parse_args(["--symbol", "BTCUSDT"])
```

## Manual Testing Checklist

### Pre-Testing Setup
- [ ] Verify Binance Testnet credentials
- [ ] Check balance in testnet account
- [ ] Verify internet connection
- [ ] Check logs directory is writable

### Market Order Testing
```bash
# Test 1: Basic market buy
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# Test 2: Market sell
python main.py --symbol BTCUSDT --side SELL --type MARKET --qty 0.001

# Test 3: Different trading pair
python main.py --symbol ETHUSDT --side BUY --type MARKET --qty 0.01

# Verification
# ✓ Order appears in Testnet Dashboard
# ✓ Log file created with DEBUG messages
# ✓ Order status shows FILLED
```

### Limit Order Testing
```bash
# Test 1: Limit buy
python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.001 --price 30000

# Test 2: Limit sell
python main.py --symbol ETHUSDT --side SELL --type LIMIT --qty 1 --price 5000

# Test 3: Different time in force
python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.001 --price 65000 --tif IOC

# Verification
# ✓ Order status shows NEW (pending)
# ✓ Order appears in open orders list
# ✓ price parameter logged correctly
```

### Stop-Market Order Testing
```bash
# Test 1: Stop-market buy
python main.py --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.001 --stop-price 63000

# Test 2: Stop-market sell
python main.py --symbol ETHUSDT --side SELL --type STOP_MARKET --qty 1 --stop-price 3000

# Verification
# ✓ Order status shows PENDING_TRIGGER
# ✓ Stop price logged correctly
# ✓ Order doesn't execute immediately
```

### Validation Testing
```bash
# Test 1: Invalid symbol (too short)
python main.py --symbol BTC --side BUY --type MARKET --qty 0.001
# Expected: ❌ VALIDATION ERROR - Symbol length

# Test 2: Invalid symbol (wrong suffix)
python main.py --symbol BTCUSD --side BUY --type MARKET --qty 0.001
# Expected: ❌ VALIDATION ERROR - Symbol end with

# Test 3: Missing price for limit
python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.001
# Expected: ❌ VALIDATION ERROR - Price required

# Test 4: Invalid quantity
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.00001
# Expected: ❌ VALIDATION ERROR - Quantity minimum

# Test 5: Wrong side
python main.py --symbol BTCUSDT --side SHORT --type MARKET --qty 0.001
# Expected: ❌ VALIDATION ERROR - Side BUY/SELL

# Test 6: Wrong order type
python main.py --symbol BTCUSDT --side BUY --type INVALID --qty 0.001
# Expected: ❌ VALIDATION ERROR - Order type
```

### Error Handling Testing
```bash
# Test 1: Disable network (unplug/disconnect)
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
# Expected: ❌ SYSTEM ERROR - Network connection error

# Test 2: Invalid API credentials (modify .env)
# Set BINANCE_API_KEY=INVALID
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
# Expected: ❌ ORDER ERROR - Invalid API Key

# Test 3: Insufficient balance
# Set quantity higher than account balance
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 1000
# Expected: ❌ ORDER ERROR - Insufficient balance
```

### Logging Testing
```bash
# Test 1: Verify log file creation
ls logs/trading_bot_*.log

# Test 2: Check log contents
tail -50 logs/trading_bot_*.log | grep -E "INFO|ERROR|DEBUG"

# Test 3: Verify rotating file handler works
# Create orders until log file > 10MB
# Verify backup files are created (*.log.1, *.log.2, etc)
```

### Options Testing
```bash
# Test 1: Reduce-only flag
python main.py --symbol BTCUSDT --side SELL --type MARKET --qty 0.001 --reduce-only

# Test 2: Position side LONG
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001 --position-side LONG

# Test 3: Position side SHORT
python main.py --symbol BTCUSDT --side SELL --type MARKET --qty 0.001 --position-side SHORT

# Test 4: Verbose mode
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001 --verbose
```

## Test Results Documentation

### Sample Test Case Template

```markdown
### Test Case: [Test Name]

**Objective**: [What is being tested]

**Setup**:
- [Prerequisites]
- [Configuration]

**Steps**:
1. [Step 1]
2. [Step 2]
3. [Step 3]

**Expected Result**:
- [Expected outcome 1]
- [Expected outcome 2]

**Actual Result**:
- [What actually happened]

**Status**: ✅ PASS / ❌ FAIL

**Notes**: [Any observations]
```

### Example Test Results

```markdown
### Test Case: Market BUY Order Placement

**Objective**: Verify market BUY orders execute successfully

**Setup**:
- Testnet API credentials configured
- Account balance > 100 USDT
- Network connectivity verified

**Steps**:
1. Run: `python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001`
2. Verify order request summary displayed
3. Verify order response with orderId received
4. Check Testnet dashboard for order

**Expected Result**:
- ✓ Order request summary printed
- ✓ Order status shows FILLED
- ✓ Order ID received from API
- ✓ Log file updated with order details
- ✓ Order visible in Testnet dashboard

**Actual Result**:
- ✓ Order request summary printed correctly
- ✓ Order status: FILLED
- ✓ Order ID: 1234567890
- ✓ Log entries created with DEBUG level
- ✓ Order visible in dashboard within 1 second

**Status**: ✅ PASS

**Notes**: Order executed instantly, no latency issues observed
```

## Performance Testing

### Latency Testing
```bash
# Measure time from command to response
time python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# Expected: < 5 seconds total
# API roundtrip: < 3 seconds
# Validation: < 0.1 seconds
```

### Load Testing
```bash
# Sequential orders (not simultaneous due to synchronous nature)
for i in {1..10}; do
  python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
  sleep 5
done
```

## Continuous Integration

### GitHub Actions Example
```yaml
name: Trading Bot Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - run: pip install -r requirements.txt pytest
      - run: pytest tests/ -v
```

---

**Last Updated**: 2026-02-19
**Status**: Ready for Testing ✅

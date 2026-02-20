# Binance Futures Trading Bot - Production-Ready Implementation

A production-ready Python trading bot for Binance Futures Testnet (USDT-M). Place market and limit orders with full validation, comprehensive error handling, and structured logging.

## Features

- ✅ **Market & Limit Orders**: Place MARKET and LIMIT orders on Binance Futures Testnet
- ✅ **Stop-Market Orders**: Implement advanced stop-market order functionality
- ✅ **Order Validation**: Comprehensive input validation for symbols, quantities, and prices
- ✅ **Exception Handling**: Robust error handling for API errors, network failures, and invalid inputs
- ✅ **Structured Logging**: Detailed logging to both console and rotating log files
- ✅ **CLI Interface**: User-friendly command-line interface with argparse
- ✅ **Modular Architecture**: Separated concerns (API client, order service, validation, logging)
- ✅ **Type Hints**: Full type hints for better code clarity
- ✅ **Production-Ready**: Clean code, docstrings, best practices

## Project Structure

```
trading_bot/
├── __init__.py              # Package initialization
├── api_client.py            # Binance API client
├── order_service.py         # Order placement service
├── validation.py            # Input validation module
├── logger.py                # Logging configuration
└── cli.py                   # CLI interface
main.py                       # Entry point
requirements.txt             # Dependencies
.env.example                 # Environment template
logs/                        # Log files (auto-created)
README.md                    # This file
```

## Installation

### 1. Clone or Download the Project

```bash
cd d:\PES\PROJECTS\internship
```

### 2. Create and Activate Virtual Environment (Recommended)

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**On Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**On Linux/Mac:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Setup Environment Variables

### 1. Get Testnet API Credentials

1. Go to https://testnet.binancefuture.com
2. Log in with your Binance account
3. Navigate to **API Management**
4. Create a new API key with **Futures trading** permissions
5. Copy the API Key and API Secret

### 2. Configure Environment Variables

**Option A: Using .env file (Recommended)**

```bash
# Copy the example file
cp .env.example .env

# Edit .env with your credentials
# Windows PowerShell:
# Note: Edit manually with your editor
```

Edit `.env` and add your credentials:
```env
BINANCE_API_KEY=your_actual_testnet_api_key
BINANCE_API_SECRET=your_actual_testnet_api_secret
```

**Option B: Set System Environment Variables**

```powershell
# Windows PowerShell:
[Environment]::SetEnvironmentVariable("BINANCE_API_KEY", "your_key", "User")
[Environment]::SetEnvironmentVariable("BINANCE_API_SECRET", "your_secret", "User")
```

### 3. Load Environment Variables

The application automatically loads from `.env` if present using `python-dotenv`.

## Usage

### General Command Structure

```bash
python main.py --symbol <SYMBOL> --side <BUY|SELL> --type <MARKET|LIMIT|STOP_MARKET> --qty <QUANTITY> [OPTIONS]
```

### Example Commands

#### 1. Market Order - Buy

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
```

Output:
```
============================================================
ORDER REQUEST SUMMARY
============================================================
Symbol:           BTCUSDT
Side:             BUY
Type:             MARKET
Quantity:         0.001
============================================================

============================================================
✅ ORDER RESPONSE
============================================================
Order ID: 1234567890
Symbol: BTCUSDT
Status: FILLED
Side: BUY
Type: MARKET
Quantity: 0.001
Executed: 0.001
Average Price: 65432.10
============================================================
```

#### 2. Limit Order - Sell

```bash
python main.py --symbol ETHUSDT --side SELL --type LIMIT --qty 1 --price 3500
```

#### 3. Stop-Market Order - Buy with Stop Price

```bash
python main.py --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.001 --stop-price 63000
```

#### 4. Limit Order with Time in Force

```bash
python main.py --symbol BNBUSDT --side BUY --type LIMIT --qty 5 --price 600 --tif IOC
```

#### 5. Reduce-Only Order (Close Position)

```bash
python main.py --symbol BTCUSDT --side SELL --type MARKET --qty 0.001 --reduce-only
```

### Available Options

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--symbol` | ✅ | - | Trading pair (e.g., BTCUSDT, ETHUSDT) |
| `--side` | ✅ | - | BUY or SELL |
| `--type` | ✅ | - | MARKET, LIMIT, or STOP_MARKET |
| `--qty` | ✅ | - | Order quantity |
| `--price` | ❌ | None | Price (required for LIMIT orders) |
| `--stop-price` | ❌ | None | Stop price (required for STOP_MARKET orders) |
| `--tif` | ❌ | GTC | Time in Force: GTC, IOC, FOK, GTX |
| `--position-side` | ❌ | BOTH | Position side: BOTH, LONG, SHORT |
| `--reduce-only` | ❌ | False | Set as reduce-only order |
| `--verbose` | ❌ | False | Enable verbose logging |

### Get Help

```bash
python main.py --help
```

## Logging

### Log Locations

- **Console**: Real-time output to terminal (INFO level and above)
- **File**: Detailed logs in `logs/trading_bot_YYYYMMDD.log`

### Log Levels

- **DEBUG**: Detailed information for debugging (API requests, parameters)
- **INFO**: General information (order placement, API responses)
- **ERROR**: Error conditions (validation failures, API errors)

### Example Log Output

**Console Output:**
```
2026-02-19 14:23:45 - INFO - Trading Bot started - Symbol: BTCUSDT, Side: BUY, Type: MARKET
2026-02-19 14:23:46 - INFO - Placing MARKET BUY order for BTCUSDT: Qty=0.001, Price=None, StopPrice=None
2026-02-19 14:23:47 - INFO - Order placed successfully - OrderID: 1234567890, Status: FILLED
```

**File Output (logs/trading_bot_20260219.log):**
```
2026-02-19 14:23:45,123 - trading_bot.cli - INFO - __init__ - Trading Bot started - Symbol: BTCUSDT, Side: BUY, Type: MARKET
2026-02-19 14:23:45,234 - trading_bot.api_client - DEBUG - _make_request - API Request: POST /fapi/v1/order | Params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': '0.001', ...}
2026-02-19 14:23:46,345 - trading_bot.api_client - DEBUG - _make_request - API Response: {'orderId': 1234567890, 'symbol': 'BTCUSDT', 'status': 'FILLED', ...}
2026-02-19 14:23:46,456 - trading_bot.order_service - INFO - place_order - Order placed successfully! Order ID: 1234567890
```

## API Reference

### BinanceAPIClient

```python
from trading_bot.api_client import BinanceAPIClient

client = BinanceAPIClient(api_key="your_key", api_secret="your_secret")

# Place an order
order_response = client.place_order(
    symbol="BTCUSDT",
    side="BUY",
    order_type="MARKET",
    quantity=Decimal("0.001")
)

# Get order status
order = client.get_order("BTCUSDT", order_id=1234567890)

# Cancel order
cancelled = client.cancel_order("BTCUSDT", order_id=1234567890)

# Get open orders
orders = client.get_open_orders("BTCUSDT")

# Get positions
positions = client.get_positions()
```

### OrderService

```python
from trading_bot.order_service import OrderService, OrderRequest
from decimal import Decimal

service = OrderService(api_client)

# Create order request
request = OrderRequest(
    symbol="BTCUSDT",
    side="BUY",
    order_type="LIMIT",
    quantity=Decimal("0.001"),
    price=Decimal("65000")
)

# Place order with validation
success, message, response = service.place_order(request)

if success:
    print(f"Order ID: {response.order_id}")
    print(f"Status: {response.status}")
else:
    print(f"Error: {message}")
```

### Input Validation

```python
from trading_bot.validation import InputValidator

validator = InputValidator()

# Validate symbol
is_valid, msg = validator.validate_symbol("BTCUSDT")

# Validate quantity
is_valid, msg = validator.validate_quantity("0.001")

# Validate price
is_valid, msg = validator.validate_price("65000")
```

## Error Handling Examples

### Invalid Symbol
```bash
$ python main.py --symbol BTC --side BUY --type MARKET --qty 0.001
❌ VALIDATION ERROR:
  - Symbol: Symbol length must be between 6 and 12 characters
```

### Missing Price for Limit Order
```bash
$ python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.001
❌ VALIDATION ERROR:
  - Price: Price is required for LIMIT orders
```

### Network Failure
```bash
❌ SYSTEM ERROR: Network connection error: Connection refused
```

### API Error
```bash
❌ ORDER ERROR: API Error (400): Invalid symbol
```

## Advanced Features

### 1. Stop-Market Orders

Place a stop-market order that triggers when price reaches the stop level:

```bash
python main.py --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.001 --stop-price 63000
```

### 2. Different Time in Force Options

**GTC (Good Till Cancelled)** - Default
```bash
python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.001 --price 65000 --tif GTC
```

**IOC (Immediate or Cancel)** - Fill immediately or cancel
```bash
python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.001 --price 65000 --tif IOC
```

**FOK (Fill or Kill)** - Fill entire order or cancel
```bash
python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.001 --price 65000 --tif FOK
```

### 3. Reduce-Only Orders

Close positions without opening new ones:

```bash
python main.py --symbol BTCUSDT --side SELL --type MARKET --qty 0.001 --reduce-only
```

### 4. Different Position Sides

**LONG** - Long position
```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001 --position-side LONG
```

**SHORT** - Short position
```bash
python main.py --symbol BTCUSDT --side SELL --type MARKET --qty 0.001 --position-side SHORT
```

## Example Log Outputs

### Market Order Log

```
2026-02-19 14:23:45,100 - trading_bot.cli - INFO - __init__ - Trading Bot started - Symbol: BTCUSDT, Side: BUY, Type: MARKET
2026-02-19 14:23:45,200 - trading_bot.order_service - INFO - place_order - Starting order placement for BTCUSDT
2026-02-19 14:23:45,300 - trading_bot.api_client - INFO - place_order - Placing MARKET BUY order for BTCUSDT: Qty=0.001, Price=None, StopPrice=None
2026-02-19 14:23:45,400 - trading_bot.api_client - DEBUG - _make_request - API Request: POST /fapi/v1/order | Params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': '0.001', 'positionSide': 'BOTH', 'reduceOnly': 'false', 'timestamp': 1708360225400, 'signature': 'abcd1234...'}
2026-02-19 14:23:46,500 - trading_bot.api_client - DEBUG - _make_request - API Response: {'orderId': 1234567890, 'symbol': 'BTCUSDT', 'status': 'FILLED', 'side': 'BUY', 'type': 'MARKET', 'origQty': '0.001', 'executedQty': '0.001', 'avgPrice': '65432.10', ...}
2026-02-19 14:23:46,600 - trading_bot.api_client - INFO - place_order - Order placed successfully - OrderID: 1234567890, Status: FILLED
2026-02-19 14:23:46,700 - trading_bot.order_service - INFO - place_order - Order placed successfully! Order ID: 1234567890
```

### Limit Order Log

```
2026-02-19 14:25:30,100 - trading_bot.cli - INFO - __init__ - Trading Bot started - Symbol: ETHUSDT, Side: SELL, Type: LIMIT
2026-02-19 14:25:30,200 - trading_bot.order_service - INFO - place_order - Starting order placement for ETHUSDT
2026-02-19 14:25:30,300 - trading_bot.api_client - INFO - place_order - Placing LIMIT SELL order for ETHUSDT: Qty=1.0, Price=3500, StopPrice=None
2026-02-19 14:25:30,400 - trading_bot.api_client - DEBUG - _make_request - API Request: POST /fapi/v1/order | Params: {'symbol': 'ETHUSDT', 'side': 'SELL', 'type': 'LIMIT', 'quantity': '1.0', 'price': '3500', 'timeInForce': 'GTC', ...}
2026-02-19 14:25:30,500 - trading_bot.api_client - DEBUG - _make_request - API Response: {'orderId': 1234567891, 'symbol': 'ETHUSDT', 'status': 'NEW', 'side': 'SELL', 'type': 'LIMIT', 'origQty': '1.0', 'executedQty': '0.0', 'price': '3500', ...}
2026-02-19 14:25:30,600 - trading_bot.api_client - INFO - place_order - Order placed successfully - OrderID: 1234567891, Status: NEW
2026-02-19 14:25:30,700 - trading_bot.order_service - INFO - place_order - Order placed successfully! Order ID: 1234567891
```

### Stop-Market Order Log

```
2026-02-19 14:27:15,100 - trading_bot.cli - INFO - __init__ - Trading Bot started - Symbol: BTCUSDT, Side: BUY, Type: STOP_MARKET
2026-02-19 14:27:15,200 - trading_bot.order_service - INFO - place_order - Starting order placement for BTCUSDT
2026-02-19 14:27:15,300 - trading_bot.api_client - INFO - place_order - Placing STOP_MARKET BUY order for BTCUSDT: Qty=0.001, Price=None, StopPrice=63000
2026-02-19 14:27:15,400 - trading_bot.api_client - DEBUG - _make_request - API Request: POST /fapi/v1/order | Params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'STOP_MARKET', 'quantity': '0.001', 'stopPrice': '63000', ...}
2026-02-19 14:27:15,500 - trading_bot.api_client - DEBUG - _make_request - API Response: {'orderId': 1234567892, 'symbol': 'BTCUSDT', 'status': 'PENDING_TRIGGER', 'side': 'BUY', 'type': 'STOP_MARKET', 'origQty': '0.001', 'executedQty': '0.0', 'stopPrice': '63000', ...}
2026-02-19 14:27:15,600 - trading_bot.api_client - INFO - place_order - Order placed successfully - OrderID: 1234567892, Status: PENDING_TRIGGER
2026-02-19 14:27:15,700 - trading_bot.order_service - INFO - place_order - Order placed successfully! Order ID: 1234567892
```

## Troubleshooting

### Issue: "BINANCE_API_KEY and BINANCE_API_SECRET environment variables are required"

**Solution:**
1. Verify `.env` file exists in the project root
2. Check credentials are correct (copy from Binance Testnet Dashboard)
3. Ensure no trailing whitespace in credentials
4. Reload environment variables (restart terminal)

**Windows PowerShell:**
```powershell
# Verify env vars are set
$env:BINANCE_API_KEY
$env:BINANCE_API_SECRET

# Or check .env file
Get-Content .env
```

### Issue: "Invalid symbol"

**Solution:**
- Verify symbol format (e.g., BTCUSDT, ETHUSDT)
- Check symbol ends with USDT, BUSD, or USDC
- Ensure symbol is uppercase

### Issue: "Price is required for LIMIT orders"

**Solution:**
- Add `--price` parameter for LIMIT orders
```bash
python main.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.001 --price 65000
```

### Issue: Network or Connection Errors

**Solution:**
1. Verify internet connection
2. Check if testnet.binancefuture.com is accessible
3. Check firewall/proxy settings
4. Examine logs in `logs/trading_bot_*.log`

### Issue: Orders Not Appearing in Testnet

**Solution:**
1. Log in to https://testnet.binancefuture.com
2. Check if orders appear in Order History
3. Verify API key has trading permissions
4. Check logs for API error responses

## Code Quality Standards

- ✅ **Type Hints**: Full type annotations for clarity
- ✅ **Docstrings**: Module, class, and function documentation
- ✅ **Error Handling**: Comprehensive exception handling
- ✅ **Validation**: Input validation at all entry points
- ✅ **Logging**: DEBUG, INFO, and ERROR level logging
- ✅ **Modularity**: Separated concerns with single responsibility
- ✅ **PEP 8**: Follows Python style guidelines
- ✅ **Production-Ready**: Tested and market-ready

## Architecture

### Dependency Flow

```
CLI (cli.py)
  └─> OrderService (order_service.py)
      ├─> BinanceAPIClient (api_client.py)
      ├─> InputValidator (validation.py)
      └─> Logger (logger.py)
```

### Request Flow

```
1. User provides CLI arguments
2. CLI parses arguments into OrderRequest
3. OrderService validates the request
4. OrderService formats request summary
5. BinanceAPIClient signs and sends API request
6. API response is parsed into OrderResponse
7. Results are logged and displayed
```

## Security Notes

⚠️ **Never commit `.env` or store credentials in code**

Best practices:
1. Use environment variables for all credentials
2. Regenerate API keys if accidentally exposed
3. Restrict API key permissions to "Futures Trading" only
4. Use IP whitelisting if available
5. Keep `python-dotenv` in development dependencies only

## Performance Considerations

- **Timeouts**: 10-second timeout for API requests
- **Rate Limiting**: Binance applies rate limits; respect them
- **Logging**: Rotating file handler with 10MB max per file
- **Decimal Precision**: Uses `Decimal` class for price accuracy

## Supported Order Types

| Type | Description | Requirements |
|------|-------------|--------------|
| MARKET | Execute immediately at market price | Quantity only |
| LIMIT | Execute at specified price or better | Quantity, Price, Time in Force |
| STOP_MARKET | Trigger market order at stop price | Quantity, Stop Price |

## Supported Trading Pairs

Any USDT-M perpetual futures pair on Binance Testnet:
- BTCUSDT, ETHUSDT, BNBUSDT
- ADAUSDT, DOGEUSDT, LTCUSDT
- And hundreds more...

## Maintenance

### Update Dependencies
```bash
pip install --upgrade -r requirements.txt
```

### Clear Logs
```bash
# Keep only recent logs
rm logs/trading_bot_202601*.log
```

## Contributing

To extend the bot:

1. **Add New Order Types**: Extend `OrderType` enum in `validation.py`
2. **Add Validation Rules**: Add methods to `InputValidator` class
3. **Add API Methods**: Extend `BinanceAPIClient` class
4. **Add CLI Options**: Extend argument parser in `cli.py`

## License

This implementation is provided as-is for educational and trading purposes.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review logs in `logs/` directory
3. Verify Binance Testnet API documentation at https://binance-docs.github.io/apidocs/futures/

## Version History

**v1.0.0** (2026-02-19)
- Initial production release
- Market, Limit, and Stop-Market orders
- Comprehensive validation and error handling
- Structured logging
- CLI interface with argparse

---

**Last Updated**: 2026-02-19
**Status**: Production-Ready ✅

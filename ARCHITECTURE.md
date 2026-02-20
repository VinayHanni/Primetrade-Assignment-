# Architecture and Design Documentation

## System Overview

The Binance Futures Trading Bot is built with a clean, modular architecture that separates concerns and follows SOLID principles.

```
┌─────────────────────────────────────────────────────────────┐
│                     CLI Interface                           │
│              (main.py → cli.py)                             │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                  Order Service Layer                        │
│          (order_service.py - Business Logic)               │
├─────────────────────┬───────────────────────────────────────┤
│                     │                                       │
│      ┌──────────────▼────────────────┐                      │
│      │  Validation Module            │                      │
│      │  (validation.py)              │                      │
│      │  - Symbol validation          │                      │
│      │  - Order type validation      │                      │
│      │  - Price/qty validation       │                      │
│      └───────────────────────────────┘                      │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                 API Client Layer                            │
│         (api_client.py - HTTP Communication)               │
├─────────────────────┬───────────────────────────────────────┤
│                     │                                       │
│      ┌──────────────▼────────────────┐                      │
│      │  Logging System               │                      │
│      │  (logger.py)                  │                      │
│      │  - File logging               │                      │
│      │  - Console output             │                      │
│      │  - Rotating handlers          │                      │
│      └───────────────────────────────┘                      │
└─────────────────────┬───────────────────────────────────────┘
                      │
              ┌───────▼────────┐
              │  Binance API   │
              │   Testnet      │
              └────────────────┘
```

## Module Descriptions

### 1. CLI Module (cli.py)

**Purpose**: Handles command-line user interface
**Responsibilities**:
- Parse command-line arguments
- Create OrderRequest objects
- Orchestrate order placement
- Handle user errors and interrupts

**Key Classes**:
- `TradingBotCLI`: Main CLI handler

**Key Methods**:
- `create_parser()`: Build argument parser
- `parse_args()`: Parse user input
- `run()`: Execute trading operation

**Example Usage**:
```python
cli = TradingBotCLI()
exit_code = cli.run()
```

### 2. Order Service Module (order_service.py)

**Purpose**: Business logic for order operations
**Responsibilities**:
- Coordinate validation
- Format order requests
- Handle order placement workflow
- Parse API responses
- Error handling and recovery

**Key Classes**:
- `OrderRequest`: Data class for order parameters
- `OrderResponse`: Data class for order results
- `OrderService`: Order orchestration logic

**Key Methods**:
- `place_order()`: Place order with full validation
- `validate_order_request()`: Comprehensive validation
- `format_order_request()`: Display order summary
- `get_order_status()`: Retrieve order details

**Validation Chain**:
```
OrderRequest → validate_order_request() → format_order_request() 
    → place_order() → API call → OrderResponse
```

### 3. API Client Module (api_client.py)

**Purpose**: HTTP communication with Binance API
**Responsibilities**:
- Authenticate requests (HMAC-SHA256)
- Construct and send HTTP requests
- Parse JSON responses
- Handle API errors and network failures
- Implement retry logic (connections)

**Key Classes**:
- `BinanceAPIClient`: Binance API wrapper

**Key Methods**:
- `place_order()`: Create order
- `get_order()`: Retrieve order status
- `cancel_order()`: Cancel existing order
- `get_open_orders()`: List pending orders
- `get_positions()`: Get current positions

**API Endpoints Used**:
- `POST /fapi/v1/order` - Place order
- `GET /fapi/v1/order` - Get order status
- `DELETE /fapi/v1/order` - Cancel order
- `GET /fapi/v1/openOrders` - List open orders
- `GET /fapi/v2/positionRisk` - Get positions
- `GET /fapi/v1/exchangeInfo` - Get market info

**Authentication**:
```
Signature = HMAC_SHA256(secret, query_string)
X-MBX-APIKEY: <api_key>
```

### 4. Validation Module (validation.py)

**Purpose**: Input validation and constraints
**Responsibilities**:
- Validate symbols
- Validate order sides and types
- Validate quantities and prices
- Enforce Binance constraints

**Key Classes**:
- `OrderType`: Enum for order types (MARKET, LIMIT, STOP_MARKET)
- `OrderSide`: Enum for sides (BUY, SELL)
- `InputValidator`: Static validation methods

**Validation Rules**:
- **Symbol**: 6-12 chars, alphanumeric, ends with USDT/BUSD/USDC
- **Quantity**: 0.001 to 999,999,999
- **Price**: 0.00000001 to 9,999,999
- **Side**: BUY or SELL
- **Order Type**: MARKET, LIMIT, or STOP_MARKET
- **Time in Force**: GTC, IOC, FOK, GTX (LIMIT only)

**Return Format**:
```python
(is_valid: bool, error_message: str)
```

### 5. Logger Module (logger.py)

**Purpose**: Centralized logging configuration
**Responsibilities**:
- Configure file and console logging
- Implement rotating file handlers
- Manage log levels
- Format log messages

**Features**:
- **File Handler**: DEBUG level, 10MB rotating
- **Console Handler**: INFO level
- **Format**: Timestamp, logger name, level, function, line, message
- **Backup**: 5 rotating log files

**Log Levels**:
- **DEBUG**: API requests/responses, detailed flow
- **INFO**: Order placement, status results
- **ERROR**: Failures, exceptions

### 6. Entry Point (main.py)

**Purpose**: Application launcher
**Responsibilities**:
- Import CLI module
- Execute main function
- Handle exit codes

## Request Flow

### 1. User Input → CLI Parsing
```
User Command
    ↓
ArgumentParser
    ↓
Parsed Args → OrderRequest
```

### 2. Validation Chain
```
OrderRequest
    ↓
validate_symbol() ← Check format, boundaries
    ↓
validate_side() ← Check BUY/SELL
    ↓
validate_order_type() ← Check market/limit/stop
    ↓
validate_quantity() ← Check Decimal range
    ↓
validate_price() ← Check if required & valid
    ↓
validate_stop_price() ← Check if required & valid
    ↓
Validation Passed ✓
```

### 3. Order Placement
```
OrderRequest
    ↓
format_order_request() ← Display summary
    ↓
place_order() ← Business logic
    ↓
BinanceAPIClient → HTTP POST
    ↓
Sign Request (HMAC-SHA256)
    ↓
Send to Binance
    ↓
Parse JSON Response
    ↓
OrderResponse
    ↓
Display Results
    ↓
Log Everything
```

### 4. Error Handling
```
Try to Place Order
    ↓
Catch ValidationError → Log & Display
    ↓
Catch API Error → Log & Display
    ↓
Catch Network Error → Log & Display
    ↓
Return (success: bool, message: str, response: OrderResponse)
```

## Data Flow

### Order Request to Response

```python
# Input
--symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# Parse
OrderRequest(
    symbol="BTCUSDT",
    side="BUY",
    order_type="MARKET",
    quantity=Decimal("0.001")
)

# Validate
✓ Symbol format OK
✓ Side valid (BUY)
✓ Order type valid (MARKET)
✓ Quantity in range (0.001)

# API Call
POST /fapi/v1/order
{
    "symbol": "BTCUSDT",
    "side": "BUY",
    "type": "MARKET",
    "quantity": "0.001",
    ...
}

# Response
{
    "orderId": 1234567890,
    "status": "FILLED",
    "executedQty": "0.001",
    "avgPrice": "65432.10",
    ...
}

# Output
OrderResponse(
    order_id=1234567890,
    status="FILLED",
    executed_qty=Decimal("0.001"),
    avg_price=Decimal("65432.10"),
    ...
)
```

## Error Handling Strategy

### Validation Errors (Pre-API)
- **Handling**: Catch, log, display to user
- **Exit**: Return immediately, don't call API
- **Example**: Invalid symbol format

### API Errors (From Binance)
- **Handling**: Parse response, log error code, display message
- **Exit**: Return error response
- **Example**: Insufficient balance

### Network Errors
- **Handling**: Catch exceptions, log details, display generic message
- **Exit**: Return error response
- **Example**: Connection timeout

### System Errors (Unexpected)
- **Handling**: Log full traceback, display generic message
- **Exit**: Return error response
- **Example**: JSON parsing failure

## Design Patterns

### 1. Dependency Injection
```python
class OrderService:
    def __init__(self, api_client: BinanceAPIClient):
        self.api_client = api_client
```

**Benefit**: Easy testing, loose coupling

### 2. Data Classes
```python
@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
```

**Benefit**: Type safety, immutable data

### 3. Enums
```python
class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
```

**Benefit**: Type-safe constants

### 4. Static Validation
```python
class InputValidator:
    @staticmethod
    def validate_symbol(symbol: str) -> Tuple[bool, str]:
        ...
```

**Benefit**: Utility class, no state needed

### 5. Tuple Returns for Status
```python
def validate_xxx() -> Tuple[bool, str]:
    return (is_valid, error_message)
```

**Benefit**: Simple, explicit status indication

## Extensibility Points

### Add New Order Type

1. **Update Validation** (validation.py):
```python
class OrderType(Enum):
    STOP_LIMIT = "STOP_LIMIT"  # Add new type
```

2. **Update Service** (order_service.py):
```python
if request.order_type.upper() == OrderType.STOP_LIMIT.value:
    if not request.price:
        errors.append("Price: Required for STOP_LIMIT orders")
```

3. **Update API Client** (api_client.py):
```python
if order_type.upper() in ["STOP_LIMIT"]:
    if not stop_price:
        raise ValueError("Stop price required")
    params["stopPrice"] = str(stop_price)
```

### Add New API Endpoint

1. Add method to `BinanceAPIClient`:
```python
def place_multi_order(self, orders: List[Dict]) -> Dict:
    return self._make_request("POST", "/fapi/v1/batchOrders", 
                             params=orders, signed=True)
```

2. Update service layer to use new method

### Add New Validation

```python
@staticmethod
def validate_notional(quantity: Decimal, price: Decimal) -> Tuple[bool, str]:
    """Validate minimum notional value."""
    notional = quantity * price
    if notional < Decimal("10"):
        return False, "Minimum notional is 10 USDT"
    return True, ""
```

## Performance Considerations

### Network
- **Timeout**: 10 seconds per request
- **Rate Limits**: Respect Binance limits (1200 weight/min)
- **Retries**: Exponential backoff for transient errors

### Logging
- **File Handler**: Rotating at 10MB
- **Storage**: 5 backup files (50MB total)
- **Performance**: Minimal overhead, async safe

### Precision
- **Decimal Class**: Precise financial calculations
- **String Serialization**: No float rounding errors

## Security Considerations

### API Key Storage
- **Method**: Environment variables (.env)
- **Protection**: Never log API secret
- **Access**: Only for instantiation

### HMAC Signing
- **Algorithm**: SHA256
- **Payload**: Timestamp-based to prevent replay
- **Header**: X-MBX-APIKEY for authentication

### Input Validation
- **Layer**: Applied at service level before API call
- **Coverage**: All user inputs validated
- **Errors**: Detailed validation feedback without exposing system info

### Error Messages
- **User-Facing**: Clear but generic (no secrets)
- **File Log**: Detailed info for debugging
- **Console**: Appropriate level of verbosity

## Testing Strategy

### Unit Tests (Recommended)
```python
def test_validate_symbol_valid():
    assert InputValidator.validate_symbol("BTCUSDT") == (True, "")

def test_validate_symbol_invalid_length():
    is_valid, msg = InputValidator.validate_symbol("BTC")
    assert not is_valid
    assert "length" in msg.lower()
```

### Integration Tests (Recommended)
```python
def test_place_market_order_success():
    client = BinanceAPIClient()
    service = OrderService(client)
    request = OrderRequest(...)
    success, msg, response = service.place_order(request)
    assert success
    assert response.order_id > 0
```

### Manual Testing
```bash
# Test market order
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# Test validation error
python main.py --symbol BTC --side BUY --type MARKET --qty 0.001

# Test limit order
python main.py --symbol ETHUSDT --side SELL --type LIMIT --qty 1 --price 3500
```

## Configuration

### Binance Constants
- **Base URL**: https://testnet.binancefuture.com
- **Version**: FAPI v1/v2
- **Symbol Range**: 6-12 characters, alphanumeric

### Order Constraints
- **Min Quantity**: 0.001
- **Max Quantity**: 999,999,999
- **Min Price**: 0.00000001
- **Time in Force**: GTC, IOC, FOK, GTX
- **Position Sides**: BOTH, LONG, SHORT

### HTTP Constraints
- **Timeout**: 10 seconds
- **Max Retries**: 3 (for transient errors)
- **Headers**: Accept JSON, User-Agent

---

**Document Version**: 1.0
**Last Updated**: 2026-02-19
**Status**: Complete ✅

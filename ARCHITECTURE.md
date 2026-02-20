# Architecture

## Overview

The bot is split into five modules. Each one has a single job, and they depend on each other in a clear chain:

```
CLI  (cli.py)
 └── OrderService  (order_service.py)
      ├── InputValidator  (validation.py)
      └── BinanceAPIClient  (api_client.py)
           └── Logger  (logger.py)
```

Everything flows top-down: the CLI parses user input, the order service validates and orchestrates, the API client talks to Binance, and the logger records what happened.

## Modules

### 1. CLI (`cli.py`)

Handles command-line arguments with `argparse`. Builds an `OrderRequest` and hands it to `OrderService`. Also catches keyboard interrupts and argument errors so the program exits cleanly.

### 2. Order Service (`order_service.py`)

This is where the main logic lives:

- **Validates** all inputs (symbol, side, type, quantity, price)
- **Checks notional** — for MARKET orders, fetches the mark price and makes sure `qty × price ≥ 100 USDT`. If it's too low, rejects the order locally and suggests a minimum quantity.
- **Calls the API client** to place the order
- **Parses the response** into an `OrderResponse` dataclass for clean output

Key classes:
- `OrderRequest` — dataclass holding the order parameters
- `OrderResponse` — dataclass holding the parsed API response
- `OrderService` — ties everything together

### 3. API Client (`api_client.py`)

Handles all HTTP communication with Binance:

- **Signing**: adds `timestamp`, computes HMAC-SHA256 signature, attaches `X-MBX-APIKEY` header
- **Request/Response**: sends the request and inspects the response before parsing — checks status code, Content-Type, empty body, and catches JSON decode errors
- **Custom exception**: `BinanceAPIError` stores `status_code`, `url`, and `raw_body` so errors are easy to debug

API endpoints used:
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/fapi/v1/order` | POST / GET / DELETE | Place, query, cancel orders |
| `/fapi/v1/openOrders` | GET | List open orders |
| `/fapi/v1/premiumIndex` | GET | Fetch mark price |
| `/fapi/v1/exchangeInfo` | GET | Symbol info |
| `/fapi/v2/account` | GET | Account balance |
| `/fapi/v2/positionRisk` | GET | Current positions |

### 4. Validation (`validation.py`)

Static validator methods that return `(is_valid: bool, error_message: str)`. Rules:

| Field | Constraints |
|-------|-------------|
| Symbol | 6–12 chars, alphanumeric, ends with USDT/BUSD/USDC |
| Quantity | 0.001 – 999,999,999 |
| Price | 0.00000001 – 9,999,999 |
| Side | BUY or SELL |
| Order type | MARKET, LIMIT, or STOP_MARKET |
| Time in force | GTC, IOC, FOK, GTX |

### 5. Logger (`logger.py`)

Sets up Python's `logging` module with two handlers:
- **File**: DEBUG level, rotating at 10 MB with 5 backups → `logs/trading_bot_YYYYMMDD.log`
- **Console**: INFO level, simpler format

Each module gets its own named logger via `get_logger(__name__)`.

## Request Flow

```
User runs CLI command
    ↓
argparse parses args → OrderRequest
    ↓
OrderService.place_order():
    1. validate_order_request()  — input checks
    2. get_mark_price()          — fetch current price (MARKET orders)
    3. notional check            — qty × price ≥ 100 USDT?
    4. api_client.place_order()  — sign, send, inspect response
    ↓
OrderResponse displayed + logged
```

## Error Handling

Errors are caught at the appropriate layer and never silently swallowed:

| Layer | Error Type | What happens |
|-------|-----------|--------------|
| Validation | Bad input | Returns early with details, no API call |
| Notional | Too small | Returns early with suggested quantity |
| API Client | HTTP 4xx/5xx | Raises `BinanceAPIError` with status, URL, body |
| API Client | Empty / non-JSON body | Raises `BinanceAPIError` with diagnostics |
| API Client | Timeout / network | Raises `RequestException` |
| Order Service | Any exception | Catches, logs traceback, returns `(False, message, None)` |

## Design Decisions

**Why dataclasses for OrderRequest / OrderResponse?**
They give you type safety and a clean `.to_dict()` / `.to_summary()` without writing boilerplate.

**Why Decimal instead of float?**
Floats have rounding issues (e.g. `0.1 + 0.2 ≠ 0.3`). Financial calculations need exact precision, so everything uses `Decimal`.

**Why a custom BinanceAPIError?**
The original code crashed with a cryptic `json.JSONDecodeError` when Binance returned an empty body. `BinanceAPIError` captures the HTTP status, URL, and raw body so you can actually debug what went wrong.

**Why check notional locally?**
Without it, the order gets sent to Binance and comes back with a vague "notional must be no smaller than 100" error. By checking locally first, we can give a better message and suggest the right quantity.

## Extending the Bot

- **New order type**: add to `OrderType` enum in `validation.py`, handle in `order_service.py` and `api_client.py`
- **New API endpoint**: add a method to `BinanceAPIClient` — it just calls `_make_request()`
- **New validation rule**: add a `@staticmethod` to `InputValidator`
- **New CLI option**: add to the argument parser in `cli.py`

---

**Last Updated**: 2026-02-20

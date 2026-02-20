# Quick Start

**Binance Futures Testnet Trading Bot** — Python, CLI-based, uses `requests` with manual HMAC-SHA256 signing.

## Setup (2 minutes)

```bash
# 1. Go to project directory
cd d:\PES\PROJECTS\internship

# 2. Create a virtual environment and activate it
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy env template and add your Testnet API keys
cp .env.example .env
# Edit .env → paste your BINANCE_API_KEY and BINANCE_API_SECRET
```

Get keys from: https://testnet.binancefuture.com → API Management → Create key with Futures Trading enabled.

## Try It

```bash
# Market buy
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.002

# Limit sell
python main.py --symbol BTCUSDT --side SELL --type LIMIT --qty 1 --price 65000

# Stop-market
python main.py --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.002 --stop-price 63000

# See all options
python main.py --help
```

> **Note**: Binance requires a minimum notional of 100 USDT per order. If your `qty × price` is below that, the bot will reject the order locally and suggest a corrected quantity.

## Project Layout

| File | What it does |
|------|-------------|
| `api_client.py` | Sends signed HTTP requests to Binance, handles response parsing |
| `order_service.py` | Validates inputs, checks notional, orchestrates order flow |
| `validation.py` | Symbol, quantity, price, side, order type validators |
| `cli.py` | Argument parsing |
| `logger.py` | Console + rotating file logging |
| `main.py` | Entry point |
| `examples.py` | Demo validation tests (run with `python examples.py`) |

## Order Types

| Type | What it does | Required params |
|------|-------------|-----------------|
| MARKET | Executes immediately at current price | `--qty` |
| LIMIT | Executes at your specified price or better | `--qty`, `--price` |
| STOP_MARKET | Triggers a market order when price hits the stop level | `--qty`, `--stop-price` |

## Common Issues

| Problem | Solution |
|---------|----------|
| "API_KEY required" | Make sure `.env` exists with correct keys |
| "Invalid symbol" | Use full pair name like BTCUSDT, not BTC |
| Notional too low | Increase `--qty` so `qty × price ≥ 100 USDT` |
| Network error | Check your internet; try `ping testnet.binancefuture.com` |

## Logs

Logs are written to `logs/trading_bot_YYYYMMDD.log`. Check them for detailed debug info if something goes wrong.

## Further Reading

- [README.md](README.md) — full documentation
- [ARCHITECTURE.md](ARCHITECTURE.md) — how the code is structured and why
- [ENV_SETUP.md](ENV_SETUP.md) — environment configuration details
- [TESTING.md](TESTING.md) — testing strategies and test cases

---

**Version**: 1.0.0 · **Last Updated**: 2026-02-20

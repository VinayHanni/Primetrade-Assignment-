# Environment Setup

## 1. Get Testnet API Keys

1. Go to https://testnet.binancefuture.com
2. Log in with your Binance account
3. Navigate to **API Management**
4. Create a new API key with **Futures Trading** permission
5. Copy both the API Key and API Secret

## 2. Configure `.env`

Copy the template and paste your keys:

```bash
cp .env.example .env
```

Edit `.env`:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

The bot loads these automatically using `python-dotenv`. You don't need to export them manually.

**Alternative**: set them as system environment variables (PowerShell):

```powershell
[Environment]::SetEnvironmentVariable("BINANCE_API_KEY", "your_key", "User")
[Environment]::SetEnvironmentVariable("BINANCE_API_SECRET", "your_secret", "User")
```

## 3. Verify Your Setup

```bash
# Check Python
python --version

# Check dependencies are installed
pip list | grep requests
pip list | grep python-dotenv

# Quick test (testnet only!)
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.002 --verbose
```

Or verify credentials programmatically:

```python
from trading_bot.api_client import BinanceAPIClient

client = BinanceAPIClient()
price = client.get_mark_price("BTCUSDT")
print(f"BTCUSDT mark price: {price}")
# If this prints a price, your keys are working.
```

## Troubleshooting

### "BINANCE_API_KEY environment variable is required"

1. Make sure `.env` exists in the project root: `Test-Path .env`
2. Check the format — no quotes around values, no trailing spaces
3. Restart your terminal after creating/editing `.env`

### Connection refused / timeout

- Check internet connectivity
- Verify `testnet.binancefuture.com` is reachable: `ping testnet.binancefuture.com`
- Check if a firewall or proxy is blocking the connection

### API returns "Invalid API-key"

- Make sure you're using **Testnet** keys (from testnet.binancefuture.com), not mainnet keys
- Regenerate the key if it was recently created — sometimes there's a short activation delay

## Security Reminders

- **Never commit `.env` to git** — it's already in `.gitignore`
- If you accidentally push your keys, regenerate them immediately on the testnet dashboard
- Only enable "Futures Trading" permission on your API key
- These are testnet keys so there's no real money at risk, but treat them like real credentials for good practice

## Rate Limits

Binance Testnet has the same rate limits as production:
- **Weight limit**: 1200 per minute
- **Order limit**: 100 per 10 seconds

The bot doesn't do anything special for rate limiting since it only places one order at a time, but keep this in mind if you extend it.

---

**Last Updated**: 2026-02-20

# Environment Variables Setup Guide

## Quick Setup

1. **Copy the example file:**
   ```bash
   cp .env.example .env
   ```

2. **Get Testnet Credentials:**
   - Visit: https://demo.binance.com/en/futures/BTCUSDT
   - Login with your Binance account
   - Go to API Management
   - Create new API key with "Futures Trading" permission
   - Copy API Key and API Secret

3. **Edit .env file:**
   ```
   BINANCE_API_KEY=5jTnhSHi8w4vd6CvUIL5tlU1W9VRaFEoOjRS7h6yTNQXLlQ93kmbzcOfmVrQ1jef
   BINANCE_API_SECRET=0VApPsfTPWmTbo6gURYG1bD5pdBykCWExDjShlU4AXPqVMXeTg4SDNhyFBvyVW48
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the bot:**
   ```bash
   python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
   ```

## Environment Variables

### BINANCE_API_KEY
- **Description**: API key from Binance Futures Testnet
- **Type**: String
- **Required**: Yes
- **Example**: `vmPUZE6mv9SD5VNHk4HlWFsOa6aKE2zvsw0MuIgMxFh7yLcuSTOaQTXxWztoHot1`

### BINANCE_API_SECRET
- **Description**: API secret from Binance Futures Testnet
- **Type**: String
- **Required**: Yes
- **Example**: `NhqPtmdSJYdKjVHjA7PZj4Mge3R5YNiP1e3UZjInClVN65XAbvqqM6A7h5hhGQ8`

### LOG_DIR (Optional)
- **Description**: Directory to store log files
- **Type**: String
- **Default**: `./logs`
- **Example**: `./trading_logs`

## Security Best Practices

⚠️ **IMPORTANT SECURITY NOTES:**

1. **Never commit .env to git:**
   ```bash
   # .env should be in .gitignore
   echo ".env" >> .gitignore
   ```

2. **Regenerate keys if exposed:**
   - If accidentally committed to GitHub
   - If server is compromised
   - Regularly per security policy

3. **Restrict API Key Permissions:**
   - Enable only "Futures Trading"
   - Disable "Margin Trading" and "Spot Trading"
   - Use IP whitelisting if available

4. **Use Testnet, Not Mainnet:**
   - Always test with testnet first
   - Never use real funds for testing

## Verification

Test your setup:

```bash
# 1. Verify Python installation
python --version

# 2. Verify dependencies
pip list | grep requests
pip list | grep python-dotenv

# 3. Test with a simple order (TESTNET ONLY)
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001 --verbose
```

## Troubleshooting Setup

### "BINANCE_API_KEY environment variable is required"

**Solution 1: Check .env file exists**
```powershell
# Windows PowerShell
Test-Path .env

# Copy template if missing
Copy-Item .env.example .env
```

**Solution 2: Check .env has correct format**
```powershell
# View .env content (hide actual values in production)
Get-Content .env
```

**Solution 3: Check environment variables**
```powershell
# Windows PowerShell
$env:BINANCE_API_KEY
$env:BINANCE_API_SECRET

# If empty, reload PowerShell / terminal
```

**Solution 4: Use absolute path (if relative path fails)**
```bash
export BINANCE_API_KEY=$(cat .env | grep BINANCE_API_KEY | cut -d= -f2)
export BINANCE_API_SECRET=$(cat .env | grep BINANCE_API_SECRET | cut -d= -f2)
```

### "Invalid symbol" API Error

**Likely cause**: Testnet credentials instead of mainnet
- **Solution**: Ensure you're using Testnet API credentials from testnet.binancefuture.com (not binance.com)

### Connection Refused

**Likely cause**: Network/firewall issue
- **Solution**: Verify testnet.binancefuture.com is accessible
  ```bash
  ping testnet.binancefuture.com
  ```

## Advanced Configuration

### Multiple API Keys (for different strategies)

Create separate .env files:
```bash
.env.trading1
.env.trading2
.env.backup
```

Then specify when running:
```powershell
# Example: Load specific env file
$env:BINANCE_API_KEY = (Get-Content .env.trading1 | Select-String "API_KEY").ToString().Split("=")[1]
```

### Custom Log Directory

Edit `.env`:
```
LOG_DIR=/var/log/trading_bot
```

Or set via environment:
```powershell
$env:LOG_DIR = "/var/log/trading_bot"
```

## Testing Your Setup

### Step 1: Verify Credentials Work

```python
from trading_bot.api_client import BinanceAPIClient

try:
    client = BinanceAPIClient()
    balance = client.get_balance()
    print("✅ API Credentials Valid!")
    print(f"Total USDT Balance: {balance['totalWalletBalance']}")
except Exception as e:
    print(f"❌ Error: {e}")
```

### Step 2: Test Order Placement

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001 --verbose
```

### Step 3: Check Logs

```bash
# View latest log file
tail -20 logs/trading_bot_*.log

# Windows PowerShell
Get-Content (Get-ChildItem logs/ | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName -Tail 20
```

## Advanced: CI/CD Integration

For automated deployments, use secrets management:

```yaml
# GitHub Actions example
env:
  BINANCE_API_KEY: ${{ secrets.BINANCE_API_KEY }}
  BINANCE_API_SECRET: ${{ secrets.BINANCE_API_SECRET }}
```

## PIN Code Protection (Optional)

Binance allows PIN code for API operations:

1. Go to Binance Testnet API Management
2. Set PIN code for API key
3. Use PIN when modifying API permissions

## Rate Limiting Considerations

Binance Testnet has rate limits:
- **Weight limit**: 1200 requests per minute
- **Order limit**: 100 orders per 10 seconds

The bot respects these by default. For high-frequency trading, implement exponential backoff:

```python
import time
from requests.exceptions import RequestException

def retry_with_backoff(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return func()
        except RequestException as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                time.sleep(wait_time)
            else:
                raise
```

---

**Last Updated**: 2026-02-19
**Status**: Ready for Production ✅

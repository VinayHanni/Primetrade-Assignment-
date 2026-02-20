"""
Binance Futures API client for the trading bot.
Handles all HTTP communication with Binance Futures Testnet API.

Endpoint: https://testnet.binancefuture.com
For live trading, use https://fapi.binance.com
"""

import os
import json
import time
import hmac
import hashlib
import requests
from typing import Dict, Any, Optional, Union, List
from urllib.parse import urlencode
from decimal import Decimal

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from trading_bot.logger import get_logger

class BinanceAPIError(Exception):
    """
    Raised when the Binance API returns an error, empty body, or non-JSON response.

    Attributes:
        status_code: HTTP status code returned by the API.
        url:         The request URL that triggered the error.
        raw_body:    The raw response body text (may be empty).
    """

    def __init__(
        self,
        status_code: int,
        url: str,
        raw_body: str,
        message: Optional[str] = None,
    ):
        self.status_code = status_code
        self.url = url
        self.raw_body = raw_body
        # Build a human-readable default message when none is provided
        default_msg = (
            f"Binance API error — HTTP {status_code}\n"
            f"  URL:  {url}\n"
            f"  Body: {raw_body[:500] if raw_body else '<empty>'}"
        )
        super().__init__(message or default_msg)


class BinanceAPIClient:
    """
    Client for interacting with Binance Futures Testnet API.
    Handles authentication, request construction, and error handling.

    Base URL: https://testnet.binancefuture.com
    All requests are signed with HMAC-SHA256 authentication.
    """

    # Binance Futures Testnet endpoint
    # For live trading, change to: https://fapi.binance.com
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """
        Initialize Binance API client.
        
        Args:
            api_key: Binance API key (defaults to BINANCE_API_KEY env var)
            api_secret: Binance API secret (defaults to BINANCE_API_SECRET env var)
        
        Raises:
            ValueError: If API credentials are not provided
        """
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        
        if not self.api_key or not self.api_secret:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET environment variables are required")
        
        self.logger = get_logger(__name__)
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "BinanceFuturesTradingBot/1.0"
        })
    
    def _sign_request(self, params: Dict[str, Any]) -> str:
        """
        Sign a request with the API secret using HMAC-SHA256.
        
        Args:
            params: Request parameters
        
        Returns:
            Signature string
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False,
    ) -> Union[Dict[str, Any], List[Any]]:
        """
        Make an HTTP request to the Binance API.

        The response is fully inspected before JSON parsing:
          1. HTTP status code is checked.
          2. Content-Type header is verified.
          3. Body emptiness is guarded against.
          4. JSON decode errors are caught and re-raised clearly.

        Args:
            method:   HTTP method (GET, POST, DELETE, etc.)
            endpoint: API endpoint path (e.g. /fapi/v1/order)
            params:   Request parameters
            signed:   Whether to sign the request with HMAC-SHA256

        Returns:
            Parsed JSON response (dict or list).

        Raises:
            BinanceAPIError:       On any API-level or response-parsing error.
            requests.RequestException: On network / timeout errors.
        """
        url = f"{self.BASE_URL}{endpoint}"
        params = params or {}

        # --- Signing -----------------------------------------------------------
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign_request(params)
            headers = {"X-MBX-APIKEY": self.api_key, **self.session.headers}
        else:
            headers = dict(self.session.headers)

        self.logger.debug(f"API Request: {method} {url} | Params: {params}")

        # --- Send request ------------------------------------------------------
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                headers=headers,
                timeout=10,
            )
        except requests.exceptions.Timeout:
            error_msg = f"API request timeout after 10 s — {method} {url}"
            self.logger.error(error_msg)
            raise requests.RequestException(error_msg)
        except requests.exceptions.ConnectionError as exc:
            error_msg = f"Network connection error: {exc} — {method} {url}"
            self.logger.error(error_msg)
            raise requests.RequestException(error_msg)

        # --- Diagnostic logging ------------------------------------------------
        status = response.status_code
        content_type = response.headers.get("Content-Type", "")
        raw_body = response.text

        self.logger.debug(
            f"API Response — HTTP {status} | "
            f"Content-Type: {content_type} | "
            f"Body length: {len(raw_body)} chars"
        )
        self.logger.debug(f"Raw response body: {raw_body[:1000]}")

        # --- Guard: HTTP error status ------------------------------------------
        if not response.ok:  # status >= 400
            # Try to pull a Binance error message out of the body
            api_msg = raw_body
            try:
                err_json = json.loads(raw_body)
                api_msg = err_json.get("msg", raw_body)
            except (json.JSONDecodeError, AttributeError):
                pass

            error_msg = (
                f"Binance API returned HTTP {status} — {api_msg}\n"
                f"  URL:  {url}\n"
                f"  Body: {raw_body[:500]}"
            )
            self.logger.error(error_msg)
            raise BinanceAPIError(status, url, raw_body, error_msg)

        # --- Guard: empty body -------------------------------------------------
        if not raw_body or not raw_body.strip():
            error_msg = (
                f"Empty response body from Binance API — HTTP {status}\n"
                f"  URL: {url}"
            )
            self.logger.error(error_msg)
            raise BinanceAPIError(status, url, raw_body, error_msg)

        # --- Guard: unexpected Content-Type ------------------------------------
        if "application/json" not in content_type:
            error_msg = (
                f"Unexpected Content-Type '{content_type}' — HTTP {status}\n"
                f"  URL:  {url}\n"
                f"  Body: {raw_body[:500]}"
            )
            self.logger.warning(error_msg)
            # Don't raise here — some Binance responses omit the header but
            # still return valid JSON.  We'll try to parse anyway below.

        # --- Parse JSON --------------------------------------------------------
        try:
            data = json.loads(raw_body)
        except json.JSONDecodeError as exc:
            error_msg = (
                f"Failed to decode JSON — {exc}\n"
                f"  HTTP {status} | Content-Type: {content_type}\n"
                f"  URL:  {url}\n"
                f"  Body: {raw_body[:500]}"
            )
            self.logger.error(error_msg)
            raise BinanceAPIError(status, url, raw_body, error_msg) from exc

        self.logger.debug(f"Parsed API response: {data}")
        return data
    
    def get_exchange_info(self) -> Dict[str, Any]:
        """
        Get exchange information including trading pairs and limits.
        
        Returns:
            Exchange info dictionary
        """
        self.logger.info("Fetching exchange information")
        return self._make_request("GET", "/fapi/v1/exchangeInfo")
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get information for a specific trading symbol.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
        
        Returns:
            Symbol information or None if not found
        """
        try:
            info = self.get_exchange_info()
            for symbol_data in info.get('symbols', []):
                if symbol_data['symbol'] == symbol.upper():
                    return symbol_data
            return None
        except Exception as e:
            self.logger.warning(f"Could not fetch symbol info for {symbol}: {str(e)}")
            return None
    
    def get_balance(self) -> Dict[str, Any]:
        """
        Get account balance information.
        
        Returns:
            Account balance data
        """
        self.logger.info("Fetching account balance")
        return self._make_request("GET", "/fapi/v2/account", signed=True)

    def get_mark_price(self, symbol: str) -> Decimal:
        """
        Fetch the current mark price for a symbol via the Premium Index endpoint.

        Uses: GET /fapi/v1/premiumIndex?symbol=<SYMBOL>

        Args:
            symbol: Trading symbol (e.g. BTCUSDT)

        Returns:
            Current mark price as Decimal.

        Raises:
            BinanceAPIError: If the API call fails.
            ValueError:      If the response doesn't contain a valid markPrice.
        """
        self.logger.info(f"Fetching mark price for {symbol}")
        data = self._make_request(
            "GET", "/fapi/v1/premiumIndex", params={"symbol": symbol.upper()}
        )

        raw_price = data.get("markPrice")
        if not raw_price:
            raise ValueError(
                f"premiumIndex response missing 'markPrice' for {symbol}: {data}"
            )

        mark_price = Decimal(str(raw_price))
        self.logger.info(f"Mark price for {symbol}: {mark_price}")
        return mark_price

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        time_in_force: str = "GTC",
        quantity: Optional[Decimal] = None,
        price: Optional[Decimal] = None,
        stop_price: Optional[Decimal] = None,
        position_side: str = "BOTH",
        reduce_only: bool = False
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (MARKET, LIMIT, or STOP_MARKET)
            time_in_force: Time in force (GTC, IOC, FOK, GTX)
            quantity: Order quantity
            price: Order price (required for LIMIT orders)
            stop_price: Stop price (required for STOP_MARKET orders)
            position_side: Position side (BOTH, LONG, SHORT)
            reduce_only: Whether this is a reduce-only order
        
        Returns:
            Order response dictionary
        
        Raises:
            ValueError: On validation or API errors
        """
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "positionSide": position_side.upper(),
            "reduceOnly": str(reduce_only).lower()
        }
        
        if quantity:
            params["quantity"] = str(quantity)
        
        if order_type.upper() in ["LIMIT", "STOP_LIMIT"]:
            if not price:
                raise ValueError("Price is required for LIMIT orders")
            params["price"] = str(price)
            params["timeInForce"] = time_in_force
        
        if order_type.upper() in ["STOP_MARKET", "STOP_LIMIT"]:
            if not stop_price:
                raise ValueError("Stop price is required for STOP orders")
            params["stopPrice"] = str(stop_price)
        
        self.logger.info(
            f"Placing {order_type} {side} order for {symbol}: "
            f"Qty={quantity}, Price={price}, StopPrice={stop_price}"
        )
        
        response = self._make_request("POST", "/fapi/v1/order", params=params, signed=True)
        
        self.logger.info(
            f"Order placed successfully - "
            f"OrderID: {response.get('orderId')}, "
            f"Status: {response.get('status')}"
        )
        
        return response
    
    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get order details by order ID.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
        
        Returns:
            Order details
        """
        params = {
            "symbol": symbol.upper(),
            "orderId": order_id
        }
        return self._make_request("GET", "/fapi/v1/order", params=params, signed=True)
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an open order.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID to cancel
        
        Returns:
            Cancelled order details
        """
        params = {
            "symbol": symbol.upper(),
            "orderId": order_id
        }
        self.logger.info(f"Cancelling order {order_id} for {symbol}")
        return self._make_request("DELETE", "/fapi/v1/order", params=params, signed=True)
    
    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """
        Get all open orders, optionally filtered by symbol.
        
        Args:
            symbol: Optional trading symbol filter
        
        Returns:
            List of open orders
        """
        params = {}
        if symbol:
            params["symbol"] = symbol.upper()
        
        self.logger.info(f"Fetching open orders {f'for {symbol}' if symbol else ''}")
        return self._make_request("GET", "/fapi/v1/openOrders", params=params, signed=True)
    
    def get_positions(self) -> list:
        """
        Get current positions on all symbols.
        
        Returns:
            List of positions
        """
        self.logger.info("Fetching current positions")
        return self._make_request("GET", "/fapi/v2/positionRisk", signed=True)

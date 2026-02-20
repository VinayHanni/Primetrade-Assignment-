"""
Binance Futures Trading Bot — Testnet order placement with validation and logging.
"""

__version__ = "1.0.0"

from trading_bot.api_client import BinanceAPIClient, BinanceAPIError
from trading_bot.order_service import OrderService
from trading_bot.validation import InputValidator
from trading_bot.logger import get_logger

__all__ = [
    "BinanceAPIClient",
    "BinanceAPIError",
    "OrderService",
    "InputValidator",
    "get_logger",
]

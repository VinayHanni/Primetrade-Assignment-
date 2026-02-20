"""
Binance Futures Trading Bot - Production-ready trading application for Binance Futures Testnet.
"""

__version__ = "1.0.0"
__author__ = "Trading Bot Team"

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

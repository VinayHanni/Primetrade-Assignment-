"""
Input validation module for the trading bot.
Validates user inputs and API responses.
"""

from enum import Enum
from typing import Tuple, Optional
from decimal import Decimal


class OrderType(Enum):
    """Supported order types."""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_MARKET = "STOP_MARKET"


class OrderSide(Enum):
    """Supported order sides."""
    BUY = "BUY"
    SELL = "SELL"


class InputValidator:
    """Validates user inputs for trading operations."""
    
    # Binance symbol format requirements
    MIN_SYMBOL_LENGTH = 6
    MAX_SYMBOL_LENGTH = 12
    
    # Price and quantity constraints
    MIN_QUANTITY = Decimal("0.001")
    MAX_QUANTITY = Decimal("999999999")
    MIN_PRICE = Decimal("0.00000001")
    MAX_PRICE = Decimal("9999999")
    
    @staticmethod
    def validate_symbol(symbol: str) -> Tuple[bool, str]:
        """
        Validate trading symbol format.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(symbol, str):
            return False, "Symbol must be a string"
        
        symbol = symbol.upper().strip()
        
        if not symbol:
            return False, "Symbol cannot be empty"
        
        if len(symbol) < InputValidator.MIN_SYMBOL_LENGTH or len(symbol) > InputValidator.MAX_SYMBOL_LENGTH:
            return False, f"Symbol length must be between {InputValidator.MIN_SYMBOL_LENGTH} and {InputValidator.MAX_SYMBOL_LENGTH} characters"
        
        if not symbol.isalnum():
            return False, "Symbol must contain only alphanumeric characters"
        
        if not symbol.endswith(("USDT", "BUSD", "USDC")):
            return False, "Symbol must end with USDT, BUSD, or USDC"
        
        return True, ""
    
    @staticmethod
    def validate_side(side: str) -> Tuple[bool, str]:
        """
        Validate order side.
        
        Args:
            side: Order side (BUY or SELL)
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(side, str):
            return False, "Side must be a string"
        
        side = side.upper().strip()
        
        if side not in [e.value for e in OrderSide]:
            valid_sides = ", ".join([e.value for e in OrderSide])
            return False, f"Side must be one of: {valid_sides}"
        
        return True, ""
    
    @staticmethod
    def validate_order_type(order_type: str) -> Tuple[bool, str]:
        """
        Validate order type.
        
        Args:
            order_type: Order type (MARKET, LIMIT, or STOP_MARKET)
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(order_type, str):
            return False, "Order type must be a string"
        
        order_type = order_type.upper().strip()
        
        if order_type not in [e.value for e in OrderType]:
            valid_types = ", ".join([e.value for e in OrderType])
            return False, f"Order type must be one of: {valid_types}"
        
        return True, ""
    
    @staticmethod
    def validate_quantity(quantity: str) -> Tuple[bool, str]:
        """
        Validate order quantity.
        
        Args:
            quantity: Order quantity as string
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            qty = Decimal(quantity)
        except Exception:
            return False, "Quantity must be a valid number"
        
        if qty < InputValidator.MIN_QUANTITY:
            return False, f"Quantity must be at least {InputValidator.MIN_QUANTITY}"
        
        if qty > InputValidator.MAX_QUANTITY:
            return False, f"Quantity cannot exceed {InputValidator.MAX_QUANTITY}"
        
        return True, ""
    
    @staticmethod
    def validate_price(price: str) -> Tuple[bool, str]:
        """
        Validate order price.
        
        Args:
            price: Order price as string
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            p = Decimal(price)
        except Exception:
            return False, "Price must be a valid number"
        
        if p < InputValidator.MIN_PRICE:
            return False, f"Price must be at least {InputValidator.MIN_PRICE}"
        
        if p > InputValidator.MAX_PRICE:
            return False, f"Price cannot exceed {InputValidator.MAX_PRICE}"
        
        return True, ""
    
    @staticmethod
    def validate_stop_price(stop_price: str) -> Tuple[bool, str]:
        """
        Validate stop price for stop orders.
        
        Args:
            stop_price: Stop price as string
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        return InputValidator.validate_price(stop_price)
    
    @staticmethod
    def validate_leverage(leverage: str) -> Tuple[bool, str]:
        """
        Validate leverage value.
        
        Args:
            leverage: Leverage value as string
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            lev = int(leverage)
        except Exception:
            return False, "Leverage must be an integer"
        
        if lev < 1 or lev > 125:
            return False, "Leverage must be between 1 and 125"
        
        return True, ""

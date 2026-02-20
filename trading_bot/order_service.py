"""
Order service layer for the trading bot.
Orchestrates order placement logic with validation and error handling.
"""

from decimal import Decimal, ROUND_CEILING
from typing import Dict, Any, Tuple
from dataclasses import dataclass, asdict

from trading_bot.api_client import BinanceAPIClient
from trading_bot.validation import InputValidator, OrderType, OrderSide
from trading_bot.logger import get_logger


@dataclass
class OrderRequest:
    """Represents an order request."""
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Decimal = None
    stop_price: Decimal = None
    time_in_force: str = "GTC"
    position_side: str = "BOTH"
    reduce_only: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary, excluding None values."""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class OrderResponse:
    """Represents an order response."""
    order_id: int
    symbol: str
    status: str
    side: str
    type: str
    quantity: Decimal
    executed_qty: Decimal
    price: Decimal = None
    avg_price: Decimal = None
    stop_price: Decimal = None
    commission_asset: str = None
    
    def to_summary(self) -> str:
        """Get a summary string of the order response."""
        summary = [
            f"Order ID: {self.order_id}",
            f"Symbol: {self.symbol}",
            f"Side: {self.side}",
            f"Type: {self.type}",
            f"Status: {self.status}",
            f"Quantity: {self.quantity}",
            f"Executed: {self.executed_qty}",
        ]
        
        if self.price:
            summary.append(f"Price: {self.price}")
        if self.avg_price:
            summary.append(f"Average Price: {self.avg_price}")
        if self.stop_price:
            summary.append(f"Stop Price: {self.stop_price}")
        
        return "\n".join(summary)


class OrderService:
    """Service for managing order operations."""
    
    def __init__(self, api_client: BinanceAPIClient):
        """
        Initialize order service.
        
        Args:
            api_client: BinanceAPIClient instance
        """
        self.api_client = api_client
        self.logger = get_logger(__name__)
        self.validator = InputValidator()
    
    def validate_order_request(self, request: OrderRequest) -> Tuple[bool, str, list]:
        """
        Validate an order request comprehensively.
        
        Args:
            request: OrderRequest instance
        
        Returns:
            Tuple of (is_valid, error_message, validation_errors)
        """
        errors = []
        
        # Validate symbol
        valid, msg = self.validator.validate_symbol(request.symbol)
        if not valid:
            errors.append(f"Symbol: {msg}")
        
        # Validate side
        valid, msg = self.validator.validate_side(request.side)
        if not valid:
            errors.append(f"Side: {msg}")
        
        # Validate order type
        valid, msg = self.validator.validate_order_type(request.order_type)
        if not valid:
            errors.append(f"Order Type: {msg}")
        
        # Validate quantity
        valid, msg = self.validator.validate_quantity(str(request.quantity))
        if not valid:
            errors.append(f"Quantity: {msg}")
        
        # Validate price for LIMIT orders
        if request.order_type.upper() == OrderType.LIMIT.value:
            if not request.price:
                errors.append("Price: Required for LIMIT orders")
            else:
                valid, msg = self.validator.validate_price(str(request.price))
                if not valid:
                    errors.append(f"Price: {msg}")
        
        # Validate stop price for STOP_MARKET orders
        if request.order_type.upper() == OrderType.STOP_MARKET.value:
            if not request.stop_price:
                errors.append("Stop Price: Required for STOP_MARKET orders")
            else:
                valid, msg = self.validator.validate_stop_price(str(request.stop_price))
                if not valid:
                    errors.append(f"Stop Price: {msg}")
        
        # Validate time in force
        valid_tif = ["GTC", "IOC", "FOK", "GTX"]
        if request.time_in_force not in valid_tif:
            errors.append(f"Time in Force: Must be one of {valid_tif}")
        
        if errors:
            return False, "Validation failed", errors
        
        return True, "", []
    
    def format_order_request(self, request: OrderRequest) -> str:
        """
        Format order request for display.
        
        Args:
            request: OrderRequest instance
        
        Returns:
            Formatted order request string
        """
        lines = [
            "=" * 60,
            "ORDER REQUEST SUMMARY",
            "=" * 60,
            f"Symbol:           {request.symbol}",
            f"Side:             {request.side}",
            f"Type:             {request.order_type}",
            f"Quantity:         {request.quantity}",
        ]
        
        if request.price:
            lines.append(f"Price:            {request.price}")
        
        if request.stop_price:
            lines.append(f"Stop Price:       {request.stop_price}")
        
        if request.order_type.upper() == OrderType.LIMIT.value:
            lines.append(f"Time in Force:    {request.time_in_force}")
        
        if request.position_side != "BOTH":
            lines.append(f"Position Side:    {request.position_side}")
        
        if request.reduce_only:
            lines.append(f"Reduce Only:      Yes")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    def place_order(self, request: OrderRequest) -> Tuple[bool, str, OrderResponse] :
        """
        Place an order with full validation and error handling.
        
        Args:
            request: OrderRequest instance
        
        Returns:
            Tuple of (success, message, order_response or None)
        """
        self.logger.info(f"Starting order placement for {request.symbol}")
        
        # Display request summary
        print("\n" + self.format_order_request(request) + "\n")
        
        # Validate request
        is_valid, error_msg, validation_errors = self.validate_order_request(request)
        if not is_valid:
            error_details = "\n  - ".join(validation_errors)
            full_msg = f"{error_msg}:\n  - {error_details}"
            self.logger.error(full_msg)
            print(f"❌ VALIDATION ERROR:\n{full_msg}\n")
            return False, full_msg, None

        # ------------------------------------------------------------------
        # Minimum notional check (Binance requires notional >= 100 USDT)
        # ------------------------------------------------------------------
        MIN_NOTIONAL = Decimal("100")

        try:
            if request.order_type.upper() == "MARKET":
                # MARKET orders have no user price — use the current mark price
                reference_price = self.api_client.get_mark_price(request.symbol)
                price_label = "mark price"
            else:
                # LIMIT / STOP_LIMIT — use the user-supplied price
                reference_price = request.price
                price_label = "limit price"

            notional = request.quantity * reference_price

            self.logger.info(
                f"Notional check — {price_label}: {reference_price}, "
                f"qty: {request.quantity}, notional: {notional:.2f} USDT"
            )

            if notional < MIN_NOTIONAL:
                # Calculate suggested minimum quantity (with 5 % safety margin)
                safe_notional = MIN_NOTIONAL * Decimal("1.05")
                min_qty = (safe_notional / reference_price).quantize(
                    Decimal("0.0001"), rounding=ROUND_CEILING
                )

                # Extract base asset (e.g. "BTC" from "BTCUSDT")
                base_asset = request.symbol.upper()
                for suffix in ("USDT", "BUSD", "USDC"):
                    if base_asset.endswith(suffix):
                        base_asset = base_asset[: -len(suffix)]
                        break

                # Format price with thousand-separator
                price_fmt = f"{reference_price:,.2f}"

                banner = (
                    "\n"
                    "============================================================\n"
                    "❌ ORDER REJECTED — Minimum Notional Requirement\n"
                    "============================================================\n"
                    f"  Symbol:              {request.symbol}\n"
                    f"  {price_label.title():22s}{price_fmt} USDT\n"
                    f"  Entered Quantity:    {request.quantity}\n"
                    f"  Current Notional:    {notional:,.2f} USDT\n"
                    f"  Minimum Required:    {MIN_NOTIONAL} USDT\n"
                    "------------------------------------------------------------\n"
                    f"  Suggested Min Qty:   {min_qty} {base_asset}\n"
                    "============================================================\n"
                )

                fail_msg = (
                    f"Order notional {notional:.2f} USDT is below the "
                    f"minimum {MIN_NOTIONAL} USDT. "
                    f"Suggested quantity: {min_qty} {base_asset}"
                )
                self.logger.error(fail_msg)
                print(banner)
                return False, fail_msg, None

            self.logger.info(f"Notional {notional:.2f} USDT ≥ {MIN_NOTIONAL} — OK")

        except Exception as e:
            warn_msg = f"Could not verify notional (proceeding anyway): {e}"
            self.logger.warning(warn_msg)

        try:
            # Place order via API
            response_data = self.api_client.place_order(
                symbol=request.symbol,
                side=request.side,
                order_type=request.order_type,
                time_in_force=request.time_in_force,
                quantity=request.quantity,
                price=request.price,
                stop_price=request.stop_price,
                position_side=request.position_side,
                reduce_only=request.reduce_only
            )
            
            # Parse response
            order_response = OrderResponse(
                order_id=response_data.get('orderId'),
                symbol=response_data.get('symbol'),
                status=response_data.get('status'),
                side=response_data.get('side'),
                type=response_data.get('type'),
                quantity=Decimal(str(response_data.get('origQty', 0))),
                executed_qty=Decimal(str(response_data.get('executedQty', 0))),
                price=Decimal(str(response_data.get('price'))) if response_data.get('price') else None,
                avg_price=Decimal(str(response_data.get('avgPrice'))) if response_data.get('avgPrice') else None,
                stop_price=Decimal(str(response_data.get('stopPrice'))) if response_data.get('stopPrice') else None,
                commission_asset=response_data.get('commissionAsset')
            )
            
            success_msg = f"Order placed successfully! Order ID: {order_response.order_id}"
            self.logger.info(success_msg)
            
            # Display response
            print("=" * 60)
            print("✅ ORDER RESPONSE")
            print("=" * 60)
            print(order_response.to_summary())
            print("=" * 60 + "\n")
            
            return True, success_msg, order_response
        
        except ValueError as e:
            error_msg = str(e)
            self.logger.error(f"API Validation Error: {error_msg}")
            print(f"❌ ORDER ERROR: {error_msg}\n")
            return False, error_msg, None
        
        except Exception as e:
            error_msg = f"Failed to place order: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            print(f"❌ SYSTEM ERROR: {error_msg}\n")
            return False, error_msg, None
    
    def get_order_status(self, symbol: str, order_id: int) -> Tuple[bool, str, Dict]:
        """
        Retrieve order status.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
        
        Returns:
            Tuple of (success, message, order_data)
        """
        try:
            self.logger.info(f"Fetching order status for {symbol} - Order {order_id}")
            order_data = self.api_client.get_order(symbol, order_id)
            msg = f"Order {order_id} status: {order_data.get('status')}"
            self.logger.info(msg)
            return True, msg, order_data
        except Exception as e:
            error_msg = f"Failed to fetch order status: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg, {}

"""
Example usage and test cases for the trading bot.
Demonstrates all major features and order types.
"""

from decimal import Decimal
from trading_bot.api_client import BinanceAPIClient
from trading_bot.order_service import OrderService, OrderRequest
from trading_bot.validation import InputValidator


def example_1_market_order():
    """
    Example 1: Place a MARKET BUY order
    
    Command:
        python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: MARKET BUY ORDER")
    print("="*70)
    
    try:
        api_client = BinanceAPIClient()
        order_service = OrderService(api_client)
        
        request = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=Decimal("0.001")
        )
        
        success, message, response = order_service.place_order(request)
        
        if success:
            print(f"\n✅ SUCCESS: {message}")
            print(f"   Order ID: {response.order_id}")
            print(f"   Status: {response.status}")
            print(f"   Executed: {response.executed_qty} {response.symbol.replace('USDT', '')}")
            if response.avg_price:
                print(f"   Avg Price: ${response.avg_price}")
        else:
            print(f"\n❌ FAILED: {message}")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")


def example_2_limit_order():
    """
    Example 2: Place a LIMIT SELL order
    
    Command:
        python main.py --symbol ETHUSDT --side SELL --type LIMIT --qty 1 --price 3500
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: LIMIT SELL ORDER")
    print("="*70)
    
    try:
        api_client = BinanceAPIClient()
        order_service = OrderService(api_client)
        
        request = OrderRequest(
            symbol="ETHUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity=Decimal("1"),
            price=Decimal("3500")
        )
        
        success, message, response = order_service.place_order(request)
        
        if success:
            print(f"\n✅ SUCCESS: {message}")
            print(f"   Order ID: {response.order_id}")
            print(f"   Status: {response.status}")
            print(f"   Price: ${response.price}")
            if response.executed_qty > 0:
                print(f"   Executed: {response.executed_qty}")
        else:
            print(f"\n❌ FAILED: {message}")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")


def example_3_stop_market_order():
    """
    Example 3: Place a STOP_MARKET BUY order
    
    Command:
        python main.py --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.001 --stop-price 63000
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: STOP-MARKET BUY ORDER")
    print("="*70)
    
    try:
        api_client = BinanceAPIClient()
        order_service = OrderService(api_client)
        
        request = OrderRequest(
            symbol="BTCUSDT",
            side="BUY",
            order_type="STOP_MARKET",
            quantity=Decimal("0.001"),
            stop_price=Decimal("63000")
        )
        
        success, message, response = order_service.place_order(request)
        
        if success:
            print(f"\n✅ SUCCESS: {message}")
            print(f"   Order ID: {response.order_id}")
            print(f"   Status: {response.status} (will trigger when price hits {response.stop_price})")
            print(f"   Quantity: {response.quantity}")
        else:
            print(f"\n❌ FAILED: {message}")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")


def example_4_validation_tests():
    """
    Example 4: Input validation examples
    
    Demonstrates error handling and validation.
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: VALIDATION TESTS")
    print("="*70)
    
    validator = InputValidator()
    
    # Test 1: Valid symbol
    print("\nTest 1: Symbol Validation")
    valid, msg = validator.validate_symbol("BTCUSDT")
    print(f"  BTCUSDT: {'✅ Valid' if valid else f'❌ Invalid - {msg}'}")
    
    valid, msg = validator.validate_symbol("BTC")
    print(f"  BTC: {'✅ Valid' if valid else f'❌ Invalid - {msg}'}")
    
    # Test 2: Valid quantity
    print("\nTest 2: Quantity Validation")
    valid, msg = validator.validate_quantity("0.001")
    print(f"  0.001: {'✅ Valid' if valid else f'❌ Invalid - {msg}'}")
    
    valid, msg = validator.validate_quantity("0.00001")
    print(f"  0.00001: {'✅ Valid' if valid else f'❌ Invalid - {msg}'}")
    
    # Test 3: Valid price
    print("\nTest 3: Price Validation")
    valid, msg = validator.validate_price("65000")
    print(f"  65000: {'✅ Valid' if valid else f'❌ Invalid - {msg}'}")
    
    valid, msg = validator.validate_price("-100")
    print(f"  -100: {'✅ Valid' if valid else f'❌ Invalid - {msg}'}")
    
    # Test 4: Order types
    print("\nTest 4: Order Type Validation")
    for order_type in ["MARKET", "LIMIT", "STOP_MARKET", "INVALID"]:
        valid, msg = validator.validate_order_type(order_type)
        status = "✅ Valid" if valid else f"❌ Invalid - {msg}"
        print(f"  {order_type}: {status}")


def example_5_error_handling():
    """
    Example 5: Error handling examples
    
    Demonstrates how errors are handled gracefully.
    """
    print("\n" + "="*70)
    print("EXAMPLE 5: ERROR HANDLING")
    print("="*70)
    
    api_client = BinanceAPIClient()
    order_service = OrderService(api_client)
    
    # Test 1: Missing required price for LIMIT order
    print("\nTest 1: Missing Price for LIMIT Order")
    request = OrderRequest(
        symbol="BTCUSDT",
        side="BUY",
        order_type="LIMIT",
        quantity=Decimal("0.001")
        # Note: price not provided
    )
    success, message, response = order_service.place_order(request)
    print(f"Result: {message}")
    
    # Test 2: Invalid symbol format
    print("\nTest 2: Invalid Symbol Format")
    request = OrderRequest(
        symbol="INVALID",
        side="BUY",
        order_type="MARKET",
        quantity=Decimal("0.001")
    )
    success, message, response = order_service.place_order(request)
    print(f"Result: {message}")
    
    # Test 3: Negative quantity
    print("\nTest 3: Invalid Quantity")
    request = OrderRequest(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=Decimal("-0.001")
    )
    success, message, response = order_service.place_order(request)
    print(f"Result: {message}")


def example_6_different_order_options():
    """
    Example 6: Orders with different options
    
    Shows various order configuration options.
    """
    print("\n" + "="*70)
    print("EXAMPLE 6: ORDERS WITH DIFFERENT OPTIONS")
    print("="*70)
    
    api_client = BinanceAPIClient()
    order_service = OrderService(api_client)
    
    # Test 1: IOC (Immediate or Cancel)
    print("\nTest 1: LIMIT Order with IOC Time in Force")
    request = OrderRequest(
        symbol="BNBUSDT",
        side="BUY",
        order_type="LIMIT",
        quantity=Decimal("0.5"),
        price=Decimal("600"),
        time_in_force="IOC"
    )
    print(f"Order Type: LIMIT")
    print(f"Time in Force: IOC (Immediate or Cancel)")
    print(f"Symbol: {request.symbol}")
    print(f"Quantity: {request.quantity}")
    print(f"Price: ${request.price}")
    
    # Test 2: Reduce-Only Order
    print("\nTest 2: Reduce-Only MARKET Order (Close Position)")
    request = OrderRequest(
        symbol="BTCUSDT",
        side="SELL",
        order_type="MARKET",
        quantity=Decimal("0.001"),
        reduce_only=True
    )
    print(f"Order Type: MARKET")
    print(f"Reduce Only: True")
    print(f"Side: SELL (closing position)")
    print(f"Quantity: {request.quantity}")
    
    # Test 3: LONG Position
    print("\nTest 3: BUY Order for LONG Position")
    request = OrderRequest(
        symbol="ETHUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=Decimal("1.0"),
        position_side="LONG"
    )
    print(f"Position Side: LONG")
    print(f"Side: BUY")
    print(f"Quantity: {request.quantity}")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("BINANCE FUTURES TRADING BOT - EXAMPLES AND TESTS")
    print("="*70)
    print("\nNote: These examples use live API calls to Testnet.")
    print("Ensure BINANCE_API_KEY and BINANCE_API_SECRET are set.")
    
    # Run examples (comment out if not testing with real API)
    # example_1_market_order()
    # example_2_limit_order()
    # example_3_stop_market_order()
    
    # Run without API calls
    example_4_validation_tests()
    example_5_error_handling()
    example_6_different_order_options()
    
    print("\n" + "="*70)
    print("Examples completed!")
    print("="*70)

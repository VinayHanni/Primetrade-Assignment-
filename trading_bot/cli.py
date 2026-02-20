"""
Command-line interface for the trading bot.
Handles user input and orchestrates order placement.
"""

import argparse
from decimal import Decimal
from typing import Optional

from trading_bot.api_client import BinanceAPIClient
from trading_bot.order_service import OrderService, OrderRequest
from trading_bot.logger import get_logger


class TradingBotCLI:
    """Command-line interface for the trading bot."""
    
    def __init__(self):
        """Initialize CLI."""
        self.logger = get_logger(__name__)
        self.api_client = BinanceAPIClient()
        self.order_service = OrderService(self.api_client)
    
    @staticmethod
    def create_parser() -> argparse.ArgumentParser:
        """
        Create and configure argument parser.
        
        Returns:
            Configured ArgumentParser instance
        """
        parser = argparse.ArgumentParser(
            description="Binance Futures Trading Bot for Testnet",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  Place a MARKET BUY order:
    python main.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
  
  Place a LIMIT SELL order:
    python main.py --symbol BTCUSDT --side SELL --type LIMIT --qty 1 --price 65000
  
  Place a STOP_MARKET order:
    python main.py --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 1 --stop-price 63000
            """
        )
        
        # Required arguments
        parser.add_argument(
            "--symbol",
            type=str,
            required=True,
            help="Trading symbol (e.g., BTCUSDT, ETHUSDT)"
        )
        
        parser.add_argument(
            "--side",
            type=str,
            required=True,
            choices=["BUY", "SELL"],
            help="Order side: BUY or SELL"
        )
        
        parser.add_argument(
            "--type",
            dest="order_type",
            type=str,
            required=True,
            choices=["MARKET", "LIMIT", "STOP_MARKET"],
            help="Order type: MARKET, LIMIT, or STOP_MARKET"
        )
        
        parser.add_argument(
            "--qty",
            "--quantity",
            type=str,
            required=True,
            dest="quantity",
            help="Order quantity (e.g., 0.001, 1.5)"
        )
        
        # Optional arguments
        parser.add_argument(
            "--price",
            type=str,
            default=None,
            help="Price (required for LIMIT orders)"
        )
        
        parser.add_argument(
            "--stop-price",
            type=str,
            default=None,
            help="Stop price (required for STOP_MARKET orders)"
        )
        
        parser.add_argument(
            "--tif",
            type=str,
            default="GTC",
            choices=["GTC", "IOC", "FOK", "GTX"],
            help="Time in force for LIMIT orders (default: GTC)"
        )
        
        parser.add_argument(
            "--position-side",
            type=str,
            default="BOTH",
            choices=["BOTH", "LONG", "SHORT"],
            help="Position side (default: BOTH)"
        )
        
        parser.add_argument(
            "--reduce-only",
            action="store_true",
            help="Set this order as reduce-only"
        )
        
        parser.add_argument(
            "--verbose",
            "-v",
            action="store_true",
            help="Enable verbose logging"
        )
        
        return parser
    
    @staticmethod
    def parse_args(args: Optional[list] = None) -> argparse.Namespace:
        """
        Parse command-line arguments.
        
        Args:
            args: Optional list of arguments to parse
        
        Returns:
            Parsed arguments
        """
        parser = TradingBotCLI.create_parser()
        return parser.parse_args(args)
    
    def run(self, args: Optional[list] = None) -> int:
        """
        Run the trading bot with provided arguments.
        
        Args:
            args: Optional list of arguments (for testing)
        
        Returns:
            Exit code (0 for success, 1 for failure)
        """
        try:
            parsed_args = self.parse_args(args)
            
            self.logger.info(f"Trading Bot started - Symbol: {parsed_args.symbol}, "
                           f"Side: {parsed_args.side}, Type: {parsed_args.order_type}")
            
            # Create order request
            order_request = OrderRequest(
                symbol=parsed_args.symbol,
                side=parsed_args.side,
                order_type=parsed_args.order_type,
                quantity=Decimal(parsed_args.quantity),
                price=Decimal(parsed_args.price) if parsed_args.price else None,
                stop_price=Decimal(parsed_args.stop_price) if parsed_args.stop_price else None,
                time_in_force=parsed_args.tif,
                position_side=parsed_args.position_side,
                reduce_only=parsed_args.reduce_only
            )
            
            # Place order
            success, message, order_response = self.order_service.place_order(order_request)
            
            return 0 if success else 1
        
        except KeyboardInterrupt:
            self.logger.info("Trading bot interrupted by user")
            print("\n⚠️  Operation cancelled by user\n")
            return 1
        
        except SystemExit as e:
            # argparse calls sys.exit on error
            if e.code != 0:
                self.logger.error("Argument parsing failed")
            return e.code
        
        except Exception as e:
            self.logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            print(f"❌ FATAL ERROR: {str(e)}\n")
            return 1


def main():
    """Main entry point."""
    cli = TradingBotCLI()
    exit_code = cli.run()
    exit(exit_code)


if __name__ == "__main__":
    main()

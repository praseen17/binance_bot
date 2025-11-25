import argparse
import logging
import sys
from loguru import logger
from basic_bot import BasicBot

# Configure logging
logger.add("bot.log", rotation="10 MB", level="INFO", format="{time} | {level} | {message}")

def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='Binance Futures Trading Bot')
    subparsers = parser.add_subparsers(dest='command', required=True)
    
    # Market order command
    market_parser = subparsers.add_parser('market', help='Place a market order')
    market_parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    market_parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    market_parser.add_argument('quantity', type=float, help='Order quantity')
    
    # Limit order command
    limit_parser = subparsers.add_parser('limit', help='Place a limit order')
    limit_parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    limit_parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    limit_parser.add_argument('quantity', type=float, help='Order quantity')
    limit_parser.add_argument('price', type=float, help='Limit price')
    
    # Stop-limit order command
    stop_limit_parser = subparsers.add_parser('stoplimit', help='Monitor and place stop-limit order')
    stop_limit_parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    stop_limit_parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    stop_limit_parser.add_argument('quantity', type=float, help='Order quantity')
    stop_limit_parser.add_argument('stop_price', type=float, help='Stop price')
    stop_limit_parser.add_argument('limit_price', type=float, help='Limit price')
    
    # Global arguments
    parser.add_argument('--simulate', action='store_true', help='Run in simulation mode')
    
    return parser.parse_args()

def main():
    """Main entry point for the CLI."""
    try:
        args = parse_args()
        bot = BasicBot(testnet=True, simulate=args.simulate)
        
        if args.command == 'market':
            result = bot.execute_market_order(args.symbol, args.side, args.quantity)
            logger.info(f"Market order result: {result}")
            
        elif args.command == 'limit':
            result = bot.execute_limit_order(args.symbol, args.side, args.quantity, args.price)
            logger.info(f"Limit order result: {result}")
            
        elif args.command == 'stoplimit':
            result = bot.monitor_stop_limit(
                args.symbol, 
                args.side, 
                args.quantity, 
                args.stop_price, 
                args.limit_price
            )
            if result:
                logger.info(f"Stop-limit order result: {result}")
                
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()

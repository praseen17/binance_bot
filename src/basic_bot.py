import os
import time
from binance.client import Client
from binance.exceptions import BinanceAPIException
from loguru import logger
from functools import wraps
import requests
from decimal import Decimal, ROUND_DOWN

class BasicBot:
    def __init__(self, testnet=True, simulate=False):
        self.testnet = testnet
        self.simulate = simulate
        self.client = None
        self.exchange_info = {}
        self._init_client()
        self._load_exchange_info()

    def _init_client(self):
        """Initialize the Binance client with API keys from environment variables."""
        if not self.simulate:
            api_key = os.getenv('BINANCE_API_KEY')
            api_secret = os.getenv('BINANCE_API_SECRET')
            
            if not api_key or not api_secret:
                logger.warning("API keys not found. Running in simulation mode.")
                self.simulate = True
                return
                
            self.client = Client(
                api_key=api_key,
                api_secret=api_secret,
                testnet=self.testnet
            )
        
        logger.info(f"Bot initialized in {'simulation' if self.simulate else 'live'} mode")

    def _load_exchange_info(self):
        """Load and cache exchange information including symbol details."""
        if self.simulate:
            # Mock exchange info for simulation
            self.exchange_info = {
                'symbols': [
                    {
                        'symbol': 'BTCUSDT',
                        'filters': [
                            {'filterType': 'PRICE_FILTER', 'tickSize': '0.01'},
                            {'filterType': 'LOT_SIZE', 'stepSize': '0.001', 'minQty': '0.001'},
                            {'filterType': 'MIN_NOTIONAL', 'minNotional': '10.00000000'}
                        ]
                    },
                    {
                        'symbol': 'ETHUSDT',
                        'filters': [
                            {'filterType': 'PRICE_FILTER', 'tickSize': '0.01'},
                            {'filterType': 'LOT_SIZE', 'stepSize': '0.01', 'minQty': '0.01'},
                            {'filterType': 'MIN_NOTIONAL', 'minNotional': '10.00000000'}
                        ]
                    },
                    {
                        'symbol': 'SOLUSDT',
                        'filters': [
                            {'filterType': 'PRICE_FILTER', 'tickSize': '0.001'},
                            {'filterType': 'LOT_SIZE', 'stepSize': '0.1', 'minQty': '0.1'},
                            {'filterType': 'MIN_NOTIONAL', 'minNotional': '5.00000000'}
                        ]
                    },
                    {
                        'symbol': 'XRPUSDT',
                        'filters': [
                            {'filterType': 'PRICE_FILTER', 'tickSize': '0.0001'},
                            {'filterType': 'LOT_SIZE', 'stepSize': '1', 'minQty': '1'},
                            {'filterType': 'MIN_NOTIONAL', 'minNotional': '10.00000000'}
                        ]
                    }
                ]
            }
            return
            
        try:
            self.exchange_info = self.client.futures_exchange_info()
            logger.info("Successfully loaded exchange info")
        except Exception as e:
            logger.error(f"Failed to load exchange info: {e}")
            raise

    def get_symbol_info(self, symbol):
        """Get symbol-specific trading rules."""
        for s in self.exchange_info['symbols']:
            if s['symbol'] == symbol.upper():
                return s
        raise ValueError(f"Symbol {symbol} not found in exchange info")

    def format_quantity(self, symbol, quantity):
        """Format quantity according to symbol's LOT_SIZE rules."""
        if self.simulate:
            return float(quantity)
            
        symbol_info = self.get_symbol_info(symbol)
        lot_size = next((f for f in symbol_info['filters'] if f['filterType'] == 'LOT_SIZE'), None)
        if not lot_size:
            return float(quantity)
            
        step_size = float(lot_size['stepSize'])
        precision = abs(Decimal(str(step_size)).as_tuple().exponent)
        return float(Decimal(str(quantity)).quantize(
            Decimal(str(step_size)), 
            rounding=ROUND_DOWN
        ))

    def format_price(self, symbol, price):
        """Format price according to symbol's PRICE_FILTER rules."""
        if self.simulate:
            return float(price)
            
        symbol_info = self.get_symbol_info(symbol)
        price_filter = next((f for f in symbol_info['filters'] if f['filterType'] == 'PRICE_FILTER'), None)
        if not price_filter:
            return float(price)
            
        tick_size = float(price_filter['tickSize'])
        precision = abs(Decimal(str(tick_size)).as_tuple().exponent)
        return float(Decimal(str(price)).quantize(
            Decimal(str(tick_size)), 
            rounding=ROUND_DOWN
        ))

    def validate_order(self, symbol, side, quantity, price=None):
        """Validate order parameters against exchange rules."""
        side = side.upper()
        if side not in ['BUY', 'SELL']:
            raise ValueError("Side must be either 'BUY' or 'SELL'")
            
        quantity = float(quantity)
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")
            
        if price is not None:
            price = float(price)
            if price <= 0:
                raise ValueError("Price must be greater than 0")
                
        # Additional validation against exchange rules
        symbol_info = self.get_symbol_info(symbol)
        
        # Check minimum notional
        if price is not None:
            min_notional = next(
                (float(f['minNotional']) 
                 for f in symbol_info['filters'] 
                 if f['filterType'] == 'MIN_NOTIONAL'),
                0.0
            )
            if price * quantity < min_notional:
                raise ValueError(
                    f"Order value ({price * quantity}) is below minimum notional ({min_notional})"
                )
        
        return True

    def execute_market_order(self, symbol, side, quantity):
        """Execute a market order."""
        self.validate_order(symbol, side, quantity)
        quantity = self.format_quantity(symbol, quantity)
        
        logger.info(f"Placing MARKET {side} order: {quantity} {symbol}")
        
        if self.simulate:
            return {
                'orderId': 'simulated_order_' + str(int(time.time())),
                'symbol': symbol,
                'side': side,
                'type': 'MARKET',
                'origQty': str(quantity),
                'status': 'FILLED',
                'fills': [{'price': '0', 'qty': str(quantity), 'commission': '0'}]
            }
            
        try:
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side.upper(),
                type='MARKET',
                quantity=quantity
            )
            logger.info(f"Order executed: {order}")
            return order
            
        except BinanceAPIException as e:
            logger.error(f"API Error: {e.message}")
            raise

    def execute_limit_order(self, symbol, side, quantity, price):
        """Place a limit order."""
        self.validate_order(symbol, side, quantity, price)
        quantity = self.format_quantity(symbol, quantity)
        price = self.format_price(symbol, price)
        
        logger.info(f"Placing LIMIT {side} order: {quantity} {symbol} @ {price}")
        
        if self.simulate:
            return {
                'orderId': 'simulated_order_' + str(int(time.time())),
                'symbol': symbol,
                'side': side,
                'type': 'LIMIT',
                'price': str(price),
                'origQty': str(quantity),
                'status': 'NEW'
            }
            
        try:
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side.upper(),
                type='LIMIT',
                timeInForce='GTC',
                quantity=quantity,
                price=price
            )
            logger.info(f"Limit order placed: {order}")
            return order
            
        except BinanceAPIException as e:
            logger.error(f"API Error: {e.message}")
            raise

    def monitor_stop_limit(self, symbol, side, quantity, stop_price, limit_price, interval=1):
        """Monitor price and place limit order when stop price is hit."""
        self.validate_order(symbol, side, quantity, stop_price)
        self.validate_order(symbol, side, quantity, limit_price)
        
        if side.upper() == 'BUY' and stop_price >= limit_price:
            raise ValueError("For BUY orders, stop price must be less than limit price")
        if side.upper() == 'SELL' and stop_price <= limit_price:
            raise ValueError("For SELL orders, stop price must be greater than limit price")
            
        logger.info(f"Starting stop-limit monitor for {symbol}: {side} {quantity} @ stop={stop_price}, limit={limit_price}")
        
        while True:
            try:
                if self.simulate:
                    # In simulation, just wait a bit and then place the order
                    time.sleep(2)
                    logger.info("Stop price hit in simulation, placing limit order...")
                    return self.execute_limit_order(symbol, side, quantity, limit_price)
                else:
                    # Get current mark price
                    mark_price = float(self.client.futures_mark_price(symbol=symbol)['markPrice'])
                    
                    # Check if stop price is hit
                    if (side.upper() == 'BUY' and mark_price <= stop_price) or \
                       (side.upper() == 'SELL' and mark_price >= stop_price):
                        logger.info(f"Stop price {stop_price} hit at mark price {mark_price}")
                        return self.execute_limit_order(symbol, side, quantity, limit_price)
                        
                    time.sleep(interval)
                    
            except KeyboardInterrupt:
                logger.info("Stop-limit monitoring stopped by user")
                return None
            except Exception as e:
                logger.error(f"Error in stop-limit monitor: {e}")
                time.sleep(5)  # Wait before retrying

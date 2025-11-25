# Binance Futures Testnet Trading Bot

A lightweight trading bot for Binance Futures Testnet with support for market, limit, and stop-limit orders.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up your Binance Testnet API keys as environment variables:
   ```bash
   # Linux/macOS
   export BINANCE_API_KEY="your_testnet_api_key"
   export BINANCE_API_SECRET="your_testnet_api_secret"
   
   # Windows
   set BINANCE_API_KEY=your_testnet_api_key
   set BINANCE_API_SECRET=your_testnet_api_secret
   ```

## Usage

### Market Order
```bash
python src/cli.py market <SYMBOL> <BUY|SELL> <QUANTITY>

# Example: Buy 0.001 BTC with market order
python src/cli.py market BTCUSDT BUY 0.001
```

### Limit Order
```bash
python src/cli.py limit <SYMBOL> <BUY|SELL> <QUANTITY> <PRICE>

# Example: Place a limit order to buy 0.001 BTC at 30000 USDT
python src/cli.py limit BTCUSDT BUY 0.001 30000
```

### Stop-Limit Order
```bash
python src/cli.py stoplimit <SYMBOL> <BUY|SELL> <QUANTITY> <STOP_PRICE> <LIMIT_PRICE>

# Example: Place a stop-limit order to sell 0.001 BTC if price drops to 29000, with limit at 28900
python src/cli.py stoplimit BTCUSDT SELL 0.001 29000 28900
```

### Simulation Mode
Add `--simulate` flag to run without placing real orders:
```bash
python src/cli.py --simulate market BTCUSDT BUY 0.001
```

## Logs
All operations are logged to `bot.log` in the project root.

## Notes
- The bot runs on Binance Testnet by default.
- All prices and quantities are automatically adjusted to match the exchange's requirements.
- In simulation mode, orders are not sent to the exchange.

# Fyers WebSocket Connection - Get All Active Options Data

A library to fetch and stream all active options data from Fyers API with WebSocket support for real-time updates.

**Available in both Python and C#!**

- 🐍 **[Python Implementation](.)** - Full-featured Python library with pandas integration
- 💠 **[C# Implementation](FyersWebSocketClient/)** - .NET 6.0+ library using official fyers-api-v3 SDK ([C# Documentation](FyersWebSocketClient/README_CSHARP.md))

## Features

- 🔍 Fetch all active options for any segment (NSE, BSE, MCX, etc.)
- 🎯 Filter options by underlying, expiry date, strike price, or option type
- 📊 Convert options data to pandas DataFrame for easy analysis
- 🔌 WebSocket support for real-time options data streaming
- 📈 Get option chains and market quotes
- 🛠️ Easy-to-use API with comprehensive error handling

## Installation

### Python Installation

1. Clone the repository:
```bash
git clone https://github.com/rajenderreddyk/fyers-websocket-connection.git
cd fyers-websocket-connection
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up configuration:
```bash
cp .env.example .env
```

4. Edit `.env` file and add your Fyers API credentials:
```
FYERS_APP_ID=your_app_id_here
FYERS_ACCESS_TOKEN=your_access_token_here
```

### C# Installation

See the **[C# Documentation](FyersWebSocketClient/README_CSHARP.md)** for detailed installation and usage instructions.

## Quick Start

### Get All Active Options

```python
from get_active_options import ActiveOptionsData

# Initialize
options_fetcher = ActiveOptionsData()

# Get all active NIFTY options
nifty_options = options_fetcher.get_all_active_options(
    segment='NSE',
    underlying='NIFTY'
)

print(f"Found {len(nifty_options)} active NIFTY options")
```

### Convert to DataFrame

```python
import pandas as pd

# Get options as DataFrame
df = options_fetcher.to_dataframe(nifty_options)
print(df.head())
```

### Filter by Expiry Date

```python
# Get options expiring on a specific date
options = options_fetcher.get_options_by_expiry(
    expiry_date='20250130',  # Format: YYYYMMDD
    underlying='NIFTY'
)
```

### Get Strike Prices

```python
# Get all available strikes for NIFTY Call options
strikes = options_fetcher.get_options_strikes('NIFTY', 'CE')
print(f"Available strikes: {strikes}")
```

### Get Expiry Dates

```python
# Get all available expiry dates for NIFTY options
expiries = options_fetcher.get_options_expiries('NIFTY')
print(f"Available expiries: {expiries}")
```

### Stream Real-time Data

```python
from get_active_options import ActiveOptionsData

def on_data(data):
    print(f"Received: {data}")

def on_error(error):
    print(f"Error: {error}")

# Initialize and stream
options_fetcher = ActiveOptionsData()

# Get some option symbols
nifty_options = options_fetcher.get_options_by_underlying('NIFTY')
symbols = [opt['symbol'] for opt in nifty_options[:5]]  # First 5 options

# Start streaming
options_fetcher.stream_options_data(
    symbols=symbols,
    callback=on_data,
    error_callback=on_error
)

# Keep running... (add your logic here)
# To stop:
# options_fetcher.stop_streaming()
```

## API Reference

### ActiveOptionsData

Main class for fetching and managing options data.

#### Methods

**`__init__(app_id=None, access_token=None)`**
Initialize the options data fetcher.

**`get_all_active_options(segment='NSE', underlying=None, expiry_date=None)`**
Get all active options with optional filters.
- `segment`: Market segment (NSE, BSE, MCX, etc.)
- `underlying`: Filter by underlying symbol
- `expiry_date`: Filter by expiry date (YYYYMMDD format)
- Returns: List of option dictionaries

**`get_options_by_underlying(underlying, segment='NSE')`**
Get all active options for a specific underlying.
- `underlying`: Underlying symbol (e.g., 'NIFTY', 'BANKNIFTY')
- Returns: List of option dictionaries

**`get_options_by_expiry(expiry_date, underlying=None, segment='NSE')`**
Get all active options for a specific expiry date.
- `expiry_date`: Expiry date in YYYYMMDD format
- `underlying`: Optional filter by underlying
- Returns: List of option dictionaries

**`get_options_strikes(underlying, option_type=None, segment='NSE')`**
Get all available strike prices for an underlying.
- `underlying`: Underlying symbol
- `option_type`: Optional filter ('CE' or 'PE')
- Returns: Sorted list of strike prices

**`get_options_expiries(underlying, segment='NSE')`**
Get all available expiry dates for an underlying.
- Returns: Sorted list of expiry dates

**`to_dataframe(options=None)`**
Convert options data to pandas DataFrame.
- `options`: Optional list of options (defaults to last fetched)
- Returns: pandas DataFrame

**`stream_options_data(symbols, callback, error_callback=None)`**
Stream real-time data for options via WebSocket.
- `symbols`: List of option symbols to stream
- `callback`: Function to call with streaming data
- `error_callback`: Optional function to call on errors

**`stop_streaming()`**
Stop WebSocket streaming.

**`get_option_chain_data(underlying, strike_range=10)`**
Get option chain data for an underlying.
- `underlying`: Underlying symbol
- `strike_range`: Number of strikes on each side of ATM
- Returns: Option chain dictionary

## Examples

### Example 1: Get All NIFTY Options

```python
from get_active_options import ActiveOptionsData

options_fetcher = ActiveOptionsData()
nifty_options = options_fetcher.get_all_active_options(underlying='NIFTY')

for option in nifty_options[:5]:
    print(f"{option['symbol']}: Strike {option['strike_price']} {option['option_type']}")
```

### Example 2: Analyze Options with Pandas

```python
from get_active_options import ActiveOptionsData

options_fetcher = ActiveOptionsData()
options = options_fetcher.get_all_active_options(underlying='BANKNIFTY')

# Convert to DataFrame
df = options_fetcher.to_dataframe(options)

# Group by expiry and option type
summary = df.groupby(['expiry', 'option_type']).size()
print(summary)
```

### Example 3: Monitor Specific Strikes

```python
from get_active_options import ActiveOptionsData
import time

options_fetcher = ActiveOptionsData()

# Get options for specific strikes
nifty_options = options_fetcher.get_options_by_underlying('NIFTY')

# Filter for specific strikes (e.g., 24000 and 24100)
target_strikes = [24000, 24100]
filtered = [
    opt for opt in nifty_options
    if opt['strike_price'] in target_strikes and opt['option_type'] == 'CE'
]

# Stream these options
symbols = [opt['symbol'] for opt in filtered]

def on_data(data):
    print(f"Update: {data}")

options_fetcher.stream_options_data(symbols, on_data)

# Run for 60 seconds
time.sleep(60)
options_fetcher.stop_streaming()
```

## Configuration

The library uses environment variables for configuration. Create a `.env` file:

```env
# Required
FYERS_APP_ID=your_app_id_here
FYERS_ACCESS_TOKEN=your_access_token_here

# Optional
LOG_LEVEL=INFO
```

### Getting Fyers API Credentials

1. Sign up at [Fyers](https://fyers.in/)
2. Create an app in the [Fyers API Dashboard](https://myapi.fyers.in/)
3. Get your App ID
4. Generate an access token using the Fyers authentication flow

## Error Handling

The library includes comprehensive error handling and logging:

```python
import logging
from get_active_options import ActiveOptionsData

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

try:
    options_fetcher = ActiveOptionsData()
    options = options_fetcher.get_all_active_options(underlying='INVALID')
except ValueError as e:
    print(f"Configuration error: {e}")
except Exception as e:
    print(f"Error: {e}")
```

## Requirements

- Python 3.7+
- fyers-apiv3>=3.0.0
- websocket-client>=1.6.0
- python-dotenv>=1.0.0
- requests>=2.31.0
- pandas>=2.0.0

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions:
- Open an issue on GitHub
- Check [Fyers API Documentation](https://myapi.fyers.in/docs/)

## Disclaimer

This library is for educational purposes. Make sure to comply with Fyers API terms of service and rate limits. Trading in financial markets involves risk.

# Fyers WebSocket Connection - Option Chain Fetcher

A Python application that fetches option chain details from the Fyers API at regular intervals (every 5 minutes by default) and optionally maintains a WebSocket connection for real-time market data.

## Features

- **Scheduled Option Chain Fetching**: Automatically fetch option chain data at configurable intervals (default: 5 minutes)
- **Real-time WebSocket Support**: Connect to Fyers WebSocket for live market data
- **Multiple Symbol Support**: Track multiple symbols simultaneously
- **Data Processing**: Process and save option chain data to JSON files
- **Configurable**: Easy configuration through environment variables
- **Robust Error Handling**: Comprehensive logging and error handling
- **Graceful Shutdown**: Handles system signals for clean shutdown

## Requirements

- Python 3.8+
- Fyers API credentials (App ID, Secret Key, Access Token)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/rajenderreddyk/fyers-websocket-connection.git
cd fyers-websocket-connection
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file from the example:
```bash
cp .env.example .env
```

5. Edit `.env` and add your Fyers API credentials:
```env
FYERS_APP_ID=your_app_id_here
FYERS_SECRET_KEY=your_secret_key_here
FYERS_ACCESS_TOKEN=your_access_token_here
SYMBOLS=NSE:NIFTY24JAN24,NSE:BANKNIFTY24JAN24
FETCH_INTERVAL_SECONDS=300
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FYERS_APP_ID` | Your Fyers App ID | Required |
| `FYERS_SECRET_KEY` | Your Fyers Secret Key | Required |
| `FYERS_ACCESS_TOKEN` | Your Fyers Access Token | Required |
| `FYERS_BASE_URL` | Fyers API base URL | `https://api-t1.fyers.in/api/v3` |
| `FYERS_WS_URL` | Fyers WebSocket URL | `wss://api-t1.fyers.in/socket/v3` |
| `FETCH_INTERVAL_SECONDS` | Interval between fetches (seconds) | `300` (5 minutes) |
| `SYMBOLS` | Comma-separated list of symbols | Empty |
| `LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING, ERROR) | `INFO` |

### Getting Fyers Access Token

To get your Fyers access token, you need to:

1. Register your app at [Fyers API Portal](https://myapi.fyers.in/)
2. Generate credentials (App ID and Secret Key)
3. Use the Fyers authentication flow to get an access token

Example authentication script:
```python
from fyers_apiv3 import fyersModel

client_id = "YOUR_APP_ID"
secret_key = "YOUR_SECRET_KEY"
redirect_uri = "https://127.0.0.1/"

# Generate auth code URL
session = fyersModel.SessionModel(
    client_id=client_id,
    secret_key=secret_key,
    redirect_uri=redirect_uri,
    response_type="code",
    grant_type="authorization_code"
)

print(session.generate_authcode())
```

## Usage

### Basic Usage

Run the application with symbols configured in `.env`:

```bash
python main.py
```

### Custom Symbols

You can modify `main.py` to use custom symbols:

```python
custom_symbols = ["NSE:NIFTY24JAN24", "NSE:BANKNIFTY24JAN24"]
app.run(symbols=custom_symbols, enable_websocket=False)
```

### With WebSocket (Real-time Data)

Enable WebSocket for real-time market data:

```python
app.run(symbols=custom_symbols, enable_websocket=True)
```

## Project Structure

```
fyers-websocket-connection/
├── config/
│   ├── __init__.py
│   └── settings.py              # Configuration management
├── src/
│   ├── __init__.py
│   ├── fyers_websocket.py      # WebSocket connection manager
│   ├── option_chain.py          # Option chain data fetching
│   ├── scheduler.py             # Task scheduling (5-min intervals)
│   └── data_processor.py        # Data processing and storage
├── data/                        # Output directory for saved data
├── .env                         # Environment variables (create from .env.example)
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore file
├── requirements.txt             # Python dependencies
├── README.md                    # This file
└── main.py                      # Application entry point
```

## How It Works

1. **Initialization**: The application loads configuration from environment variables
2. **Option Chain Fetcher**: Creates an instance to interact with Fyers REST API
3. **Scheduler**: Sets up a background scheduler to fetch data every N seconds
4. **Data Processing**: Processes fetched data and optionally saves to JSON files
5. **Continuous Operation**: Runs continuously until interrupted (Ctrl+C)

### Data Flow

```
┌─────────────────┐
│   Scheduler     │ (Every 5 minutes)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Option Chain    │ → Fetch option chains for all symbols
│ Fetcher         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Data Processor  │ → Process, display, and save data
└─────────────────┘
         │
         ▼
    JSON Files (optional)
```

## Output

### Console Output

The application displays:
- Option chain summaries for each symbol
- Underlying prices
- Number of call and put options
- Fetch timestamps
- Next scheduled fetch time

### File Output

If `save_to_file` is enabled (default: True), data is saved to:
```
data/option_chain_YYYYMMDD_HHMMSS.json
```

Example output structure:
```json
{
  "timestamp": "2024-01-15T10:30:00.123456",
  "fetch_time": "2024-01-15 10:30:00",
  "symbols": {
    "NSE:NIFTY24JAN24": {
      "symbol": "NSE:NIFTY24JAN24",
      "summary": {
        "total_contracts": 50,
        "call_options": 25,
        "put_options": 25,
        "underlying_price": 21500.50
      },
      "raw_data": { ... }
    }
  }
}
```

## Logging

Logs are written to:
- **Console**: Real-time logging output
- **File**: `fyers_websocket.log`

Log levels can be configured via the `LOG_LEVEL` environment variable.

## Modules

### 1. `option_chain.py`
- Fetches option chain data from Fyers REST API
- Supports multiple symbols
- Includes methods for quotes and market depth

### 2. `scheduler.py`
- Manages periodic data fetching
- Uses APScheduler for reliable scheduling
- Supports pause, resume, and interval updates

### 3. `data_processor.py`
- Processes raw option chain data
- Generates summaries and statistics
- Saves data to JSON files

### 4. `fyers_websocket.py`
- Manages WebSocket connection to Fyers
- Handles real-time market data
- Supports subscription management

### 5. `main.py`
- Application entry point
- Coordinates all components
- Handles graceful shutdown

## Error Handling

The application includes comprehensive error handling:
- Network failures with automatic retry logic
- Invalid API responses
- Configuration validation
- Graceful shutdown on interruption

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/
```

### Code Style

```bash
# Install development dependencies
pip install black flake8 mypy

# Format code
black .

# Lint code
flake8 .

# Type check
mypy .
```

## Troubleshooting

### Common Issues

1. **Invalid Access Token**
   - Ensure your access token is valid and not expired
   - Regenerate token using Fyers authentication flow

2. **No Symbols Configured**
   - Add symbols to `.env` file or pass them programmatically
   - Use correct symbol format (e.g., `NSE:NIFTY24JAN24`)

3. **API Rate Limits**
   - Fyers API has rate limits; adjust `FETCH_INTERVAL_SECONDS` accordingly
   - Monitor logs for rate limit errors

4. **WebSocket Connection Issues**
   - Check network connectivity
   - Verify WebSocket URL is correct
   - Ensure access token has WebSocket permissions

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License.

## Disclaimer

This software is for educational and research purposes only. Use at your own risk. The authors are not responsible for any financial losses incurred while using this software.

## Support

For issues, questions, or contributions, please open an issue on GitHub:
https://github.com/rajenderreddyk/fyers-websocket-connection/issues

## Acknowledgments

- [Fyers API Documentation](https://myapi.fyers.in/docs/)
- [APScheduler](https://apscheduler.readthedocs.io/)

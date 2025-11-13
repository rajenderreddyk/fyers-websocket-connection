"""
Module to fetch all active options data from Fyers API
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd
from fyers_client import FyersClient
from websocket_handler import FyersWebSocket
import config

logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)


class ActiveOptionsData:
    """Class to fetch and manage active options data"""

    def __init__(self, app_id: str = None, access_token: str = None):
        """
        Initialize Active Options Data fetcher

        Args:
            app_id: Fyers App ID (optional, defaults to config)
            access_token: Fyers Access Token (optional, defaults to config)
        """
        self.client = FyersClient(app_id, access_token)
        self.ws = None
        self.active_options = []

    def get_all_active_options(
        self,
        segment: str = 'NSE',
        underlying: Optional[str] = None,
        expiry_date: Optional[str] = None
    ) -> List[Dict]:
        """
        Get all active options for a segment

        Args:
            segment: Market segment (NSE, BSE, MCX, etc.)
            underlying: Filter by underlying symbol (e.g., 'NIFTY', 'BANKNIFTY')
            expiry_date: Filter by expiry date (format: 'YYYYMMDD')

        Returns:
            List of active options with their details
        """
        logger.info(f"Fetching active options for segment: {segment}")

        # Get master symbol data
        symbols = self.client.get_master_symbol_data(segment)

        if not symbols:
            logger.warning("No symbols found")
            return []

        # Filter for options only
        options = [s for s in symbols if s.get('option_type') in ['CE', 'PE']]
        logger.info(f"Found {len(options)} total options")

        # Apply filters
        if underlying:
            options = [opt for opt in options if underlying.upper() in opt.get('symbol', '').upper()]
            logger.info(f"After filtering by underlying '{underlying}': {len(options)} options")

        if expiry_date:
            options = [opt for opt in options if opt.get('expiry') == expiry_date]
            logger.info(f"After filtering by expiry '{expiry_date}': {len(options)} options")

        # Filter for active options (not expired)
        today = datetime.now().strftime('%Y%m%d')
        active_options = [
            opt for opt in options
            if opt.get('expiry', '99999999') >= today
        ]

        logger.info(f"Total active options: {len(active_options)}")
        self.active_options = active_options

        return active_options

    def get_options_by_underlying(self, underlying: str, segment: str = 'NSE') -> List[Dict]:
        """
        Get all active options for a specific underlying

        Args:
            underlying: Underlying symbol (e.g., 'NIFTY', 'BANKNIFTY', 'RELIANCE')
            segment: Market segment

        Returns:
            List of active options for the underlying
        """
        return self.get_all_active_options(segment=segment, underlying=underlying)

    def get_options_by_expiry(
        self,
        expiry_date: str,
        underlying: Optional[str] = None,
        segment: str = 'NSE'
    ) -> List[Dict]:
        """
        Get all active options for a specific expiry date

        Args:
            expiry_date: Expiry date (format: 'YYYYMMDD')
            underlying: Optional filter by underlying symbol
            segment: Market segment

        Returns:
            List of active options for the expiry date
        """
        return self.get_all_active_options(
            segment=segment,
            underlying=underlying,
            expiry_date=expiry_date
        )

    def get_options_strikes(
        self,
        underlying: str,
        option_type: Optional[str] = None,
        segment: str = 'NSE'
    ) -> List[float]:
        """
        Get all available strike prices for an underlying

        Args:
            underlying: Underlying symbol
            option_type: Filter by option type ('CE' or 'PE')
            segment: Market segment

        Returns:
            Sorted list of unique strike prices
        """
        options = self.get_options_by_underlying(underlying, segment)

        if option_type:
            options = [opt for opt in options if opt.get('option_type') == option_type.upper()]

        strikes = sorted(set(opt.get('strike_price', 0) for opt in options if opt.get('strike_price')))
        return strikes

    def get_options_expiries(self, underlying: str, segment: str = 'NSE') -> List[str]:
        """
        Get all available expiry dates for an underlying

        Args:
            underlying: Underlying symbol
            segment: Market segment

        Returns:
            Sorted list of expiry dates
        """
        options = self.get_options_by_underlying(underlying, segment)
        expiries = sorted(set(opt.get('expiry', '') for opt in options if opt.get('expiry')))
        return expiries

    def to_dataframe(self, options: Optional[List[Dict]] = None) -> pd.DataFrame:
        """
        Convert options data to pandas DataFrame

        Args:
            options: List of options (optional, defaults to last fetched)

        Returns:
            DataFrame with options data
        """
        if options is None:
            options = self.active_options

        if not options:
            logger.warning("No options data to convert")
            return pd.DataFrame()

        df = pd.DataFrame(options)

        # Select and order relevant columns
        columns = [
            'symbol', 'underlying', 'strike_price', 'option_type',
            'expiry', 'exchange', 'segment', 'instrument_type'
        ]
        available_columns = [col for col in columns if col in df.columns]

        return df[available_columns] if available_columns else df

    def stream_options_data(
        self,
        symbols: List[str],
        callback,
        error_callback=None
    ):
        """
        Stream real-time data for options via WebSocket

        Args:
            symbols: List of option symbols to stream
            callback: Function to call with streaming data
            error_callback: Optional function to call on errors
        """
        if not self.ws:
            self.ws = FyersWebSocket(self.client.app_id, self.client.access_token)

        # Set callbacks
        self.ws.set_data_callback(callback)
        if error_callback:
            self.ws.set_error_callback(error_callback)

        # Connect and subscribe
        if self.ws.connect():
            logger.info("WebSocket connected successfully")
            self.ws.subscribe(symbols)
        else:
            logger.error("Failed to connect to WebSocket")

    def stop_streaming(self):
        """Stop WebSocket streaming"""
        if self.ws:
            self.ws.disconnect()
            self.ws = None

    def get_option_chain_data(self, underlying: str, strike_range: int = 10) -> Dict:
        """
        Get option chain data for an underlying

        Args:
            underlying: Underlying symbol
            strike_range: Number of strikes on each side of ATM

        Returns:
            Option chain data dictionary
        """
        return self.client.get_option_chain(underlying, strike_range)


def main():
    """Example usage"""
    try:
        # Validate configuration
        config.validate_config()

        # Initialize options data fetcher
        options_fetcher = ActiveOptionsData()

        # Example 1: Get all active options for NIFTY
        print("\n=== Example 1: Getting all active NIFTY options ===")
        nifty_options = options_fetcher.get_all_active_options(
            segment='NSE',
            underlying='NIFTY'
        )
        print(f"Found {len(nifty_options)} active NIFTY options")

        # Example 2: Get options as DataFrame
        print("\n=== Example 2: Converting to DataFrame ===")
        df = options_fetcher.to_dataframe(nifty_options)
        print(df.head(10))

        # Example 3: Get available strike prices
        print("\n=== Example 3: Getting NIFTY CE strike prices ===")
        strikes = options_fetcher.get_options_strikes('NIFTY', 'CE')
        print(f"Available strikes: {strikes[:10]}...")  # Show first 10

        # Example 4: Get available expiry dates
        print("\n=== Example 4: Getting NIFTY expiry dates ===")
        expiries = options_fetcher.get_options_expiries('NIFTY')
        print(f"Available expiries: {expiries}")

        # Example 5: Get BANKNIFTY options
        print("\n=== Example 5: Getting all active BANKNIFTY options ===")
        banknifty_options = options_fetcher.get_all_active_options(
            segment='NSE',
            underlying='BANKNIFTY'
        )
        print(f"Found {len(banknifty_options)} active BANKNIFTY options")

    except ValueError as e:
        logger.error(f"Configuration error: {str(e)}")
        print("\nPlease set up your .env file with FYERS_APP_ID and FYERS_ACCESS_TOKEN")
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        raise


if __name__ == '__main__':
    main()

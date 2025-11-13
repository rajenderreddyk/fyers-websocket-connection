import logging
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime
from config.settings import settings

logger = logging.getLogger(__name__)


class OptionChainFetcher:
    """Fetches option chain details from Fyers API."""

    def __init__(self, access_token: str):
        """Initialize the option chain fetcher.

        Args:
            access_token: Fyers API access token
        """
        self.access_token = access_token
        self.base_url = settings.fyers_base_url
        self.headers = {
            "Authorization": f"{access_token}"
        }

    def get_option_chain(self, symbol: str, strike_count: int = 10) -> Optional[Dict[str, Any]]:
        """Fetch option chain for a given symbol.

        Args:
            symbol: Trading symbol (e.g., 'NSE:NIFTY23DEC23')
            strike_count: Number of strikes above and below ATM

        Returns:
            Dictionary containing option chain data or None if failed
        """
        try:
            url = f"{self.base_url}/optionchain"
            params = {
                "symbol": symbol,
                "strikecount": strike_count
            }

            logger.info(f"Fetching option chain for {symbol}")
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()

            data = response.json()

            if data.get("s") == "ok":
                logger.info(f"Successfully fetched option chain for {symbol}")
                return data.get("data", {})
            else:
                logger.error(f"Error fetching option chain: {data.get('message')}")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {symbol}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching option chain: {str(e)}")
            return None

    def get_all_active_contracts(
        self,
        symbols: List[str],
        strike_count: int = 10
    ) -> Dict[str, Optional[Dict[str, Any]]]:
        """Fetch option chains for multiple symbols.

        Args:
            symbols: List of trading symbols
            strike_count: Number of strikes above and below ATM

        Returns:
            Dictionary mapping symbols to their option chain data
        """
        results = {}
        timestamp = datetime.now().isoformat()

        logger.info(f"Fetching option chains for {len(symbols)} symbols at {timestamp}")

        for symbol in symbols:
            option_chain = self.get_option_chain(symbol, strike_count)
            results[symbol] = option_chain

        return results

    def get_quotes(self, symbols: List[str]) -> Optional[Dict[str, Any]]:
        """Fetch current quotes for given symbols.

        Args:
            symbols: List of trading symbols

        Returns:
            Dictionary containing quote data or None if failed
        """
        try:
            url = f"{self.base_url}/quotes"
            params = {
                "symbols": ",".join(symbols)
            }

            logger.info(f"Fetching quotes for {len(symbols)} symbols")
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()

            data = response.json()

            if data.get("s") == "ok":
                logger.info("Successfully fetched quotes")
                return data.get("d", [])
            else:
                logger.error(f"Error fetching quotes: {data.get('message')}")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for quotes: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching quotes: {str(e)}")
            return None

    def get_market_depth(self, symbol: str, ohlcv_flag: int = 1) -> Optional[Dict[str, Any]]:
        """Fetch market depth for a given symbol.

        Args:
            symbol: Trading symbol
            ohlcv_flag: Flag to include OHLCV data (1 or 0)

        Returns:
            Dictionary containing market depth data or None if failed
        """
        try:
            url = f"{self.base_url}/depth"
            params = {
                "symbol": symbol,
                "ohlcv_flag": ohlcv_flag
            }

            logger.info(f"Fetching market depth for {symbol}")
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()

            data = response.json()

            if data.get("s") == "ok":
                logger.info(f"Successfully fetched market depth for {symbol}")
                return data.get("d", {})
            else:
                logger.error(f"Error fetching market depth: {data.get('message')}")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {symbol}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching market depth: {str(e)}")
            return None

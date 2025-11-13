"""
Fyers API Client for REST API operations
"""
import requests
import logging
from typing import Dict, List, Optional
import config

logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)


class FyersClient:
    """Client for Fyers REST API operations"""

    def __init__(self, app_id: str = None, access_token: str = None):
        """
        Initialize Fyers Client

        Args:
            app_id: Fyers App ID (optional, defaults to config)
            access_token: Fyers Access Token (optional, defaults to config)
        """
        self.app_id = app_id or config.FYERS_APP_ID
        self.access_token = access_token or config.FYERS_ACCESS_TOKEN
        self.base_url = config.FYERS_BASE_URL

        if not self.app_id or not self.access_token:
            raise ValueError("App ID and Access Token are required")

        self.headers = {
            'Authorization': f'{self.app_id}:{self.access_token}'
        }

    def get_master_symbol_data(self, segment: str = 'NSE') -> List[Dict]:
        """
        Get master symbol data for a segment

        Args:
            segment: Market segment (NSE, BSE, MCX, etc.)

        Returns:
            List of symbol data
        """
        try:
            url = f'{self.base_url}/data/master-symbols/{segment}'
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()

            data = response.json()
            if data.get('s') == 'ok':
                return data.get('data', [])
            else:
                logger.error(f"Error fetching master symbols: {data.get('message')}")
                return []
        except Exception as e:
            logger.error(f"Exception fetching master symbols: {str(e)}")
            return []

    def get_quotes(self, symbols: List[str]) -> Dict:
        """
        Get quotes for multiple symbols

        Args:
            symbols: List of symbol strings

        Returns:
            Dictionary with quote data
        """
        try:
            url = f'{self.base_url}/data/quotes'
            payload = {
                'symbols': ','.join(symbols)
            }
            response = requests.get(url, headers=self.headers, params=payload)
            response.raise_for_status()

            data = response.json()
            return data
        except Exception as e:
            logger.error(f"Exception fetching quotes: {str(e)}")
            return {}

    def search_symbols(self, query: str) -> List[Dict]:
        """
        Search for symbols

        Args:
            query: Search query string

        Returns:
            List of matching symbols
        """
        try:
            url = f'{self.base_url}/data/search'
            params = {'q': query}
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()

            data = response.json()
            if data.get('s') == 'ok':
                return data.get('data', [])
            else:
                logger.error(f"Error searching symbols: {data.get('message')}")
                return []
        except Exception as e:
            logger.error(f"Exception searching symbols: {str(e)}")
            return []

    def get_option_chain(self, symbol: str, strike_range: int = 10) -> Dict:
        """
        Get option chain for a symbol

        Args:
            symbol: Underlying symbol (e.g., 'NIFTY', 'BANKNIFTY')
            strike_range: Number of strikes to fetch on each side

        Returns:
            Option chain data
        """
        try:
            url = f'{self.base_url}/data/optionchain'
            params = {
                'symbol': symbol,
                'strikecount': strike_range
            }
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()

            data = response.json()
            return data
        except Exception as e:
            logger.error(f"Exception fetching option chain: {str(e)}")
            return {}

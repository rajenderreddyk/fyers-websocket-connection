import logging
import json
from typing import Callable, List, Optional
from fyers_apiv3 import fyersModel
from fyers_apiv3.FyersWebsocket import data_ws

logger = logging.getLogger(__name__)


class FyersWebSocketConnection:
    """Manages WebSocket connection to Fyers for real-time market data."""

    def __init__(self, access_token: str, on_message_callback: Optional[Callable] = None):
        """Initialize WebSocket connection.

        Args:
            access_token: Fyers API access token
            on_message_callback: Optional callback function for incoming messages
        """
        self.access_token = access_token
        self.on_message_callback = on_message_callback or self._default_on_message
        self.data_type = "SymbolUpdate"
        self.symbol_list = []
        self.ws_client = None

    def _default_on_message(self, message):
        """Default message handler.

        Args:
            message: WebSocket message data
        """
        logger.info(f"Received message: {message}")
        print(f"Market Data: {json.dumps(message, indent=2)}")

    def _on_error(self, message):
        """Handle WebSocket errors.

        Args:
            message: Error message
        """
        logger.error(f"WebSocket Error: {message}")

    def _on_close(self, message):
        """Handle WebSocket connection close.

        Args:
            message: Close message
        """
        logger.info(f"WebSocket connection closed: {message}")

    def _on_open(self):
        """Handle WebSocket connection open."""
        logger.info("WebSocket connection opened successfully")
        if self.symbol_list:
            self.subscribe_symbols(self.symbol_list)

    def connect(self, symbols: List[str]):
        """Establish WebSocket connection and subscribe to symbols.

        Args:
            symbols: List of symbols to subscribe to
        """
        try:
            self.symbol_list = symbols

            # Create WebSocket client
            self.ws_client = data_ws.FyersDataSocket(
                access_token=self.access_token,
                log_path="",
                litemode=False,
                write_to_file=False,
                reconnect=True,
                on_connect=self._on_open,
                on_close=self._on_close,
                on_error=self._on_error,
                on_message=self.on_message_callback
            )

            # Subscribe to symbols
            if symbols:
                self.ws_client.subscribe(symbols=symbols, data_type=self.data_type)
                logger.info(f"Subscribed to {len(symbols)} symbols")

            # Keep connection alive
            self.ws_client.keep_running()

        except Exception as e:
            logger.error(f"Failed to establish WebSocket connection: {str(e)}")
            raise

    def subscribe_symbols(self, symbols: List[str]):
        """Subscribe to additional symbols.

        Args:
            symbols: List of symbols to subscribe to
        """
        if self.ws_client:
            try:
                self.ws_client.subscribe(symbols=symbols, data_type=self.data_type)
                self.symbol_list.extend(symbols)
                logger.info(f"Subscribed to {len(symbols)} additional symbols")
            except Exception as e:
                logger.error(f"Failed to subscribe to symbols: {str(e)}")
        else:
            logger.warning("WebSocket client not initialized")

    def unsubscribe_symbols(self, symbols: List[str]):
        """Unsubscribe from symbols.

        Args:
            symbols: List of symbols to unsubscribe from
        """
        if self.ws_client:
            try:
                self.ws_client.unsubscribe(symbols=symbols, data_type=self.data_type)
                for symbol in symbols:
                    if symbol in self.symbol_list:
                        self.symbol_list.remove(symbol)
                logger.info(f"Unsubscribed from {len(symbols)} symbols")
            except Exception as e:
                logger.error(f"Failed to unsubscribe from symbols: {str(e)}")
        else:
            logger.warning("WebSocket client not initialized")

    def disconnect(self):
        """Close WebSocket connection."""
        if self.ws_client:
            try:
                self.ws_client.close()
                logger.info("WebSocket connection closed")
            except Exception as e:
                logger.error(f"Error closing WebSocket connection: {str(e)}")
        else:
            logger.warning("WebSocket client not initialized")

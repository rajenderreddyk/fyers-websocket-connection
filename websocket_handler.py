"""
WebSocket handler for Fyers real-time data streaming
"""
import json
import logging
import threading
import time
from typing import Callable, List, Optional
import websocket
import config

logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)


class FyersWebSocket:
    """WebSocket handler for Fyers real-time data"""

    def __init__(self, app_id: str = None, access_token: str = None):
        """
        Initialize WebSocket handler

        Args:
            app_id: Fyers App ID (optional, defaults to config)
            access_token: Fyers Access Token (optional, defaults to config)
        """
        self.app_id = app_id or config.FYERS_APP_ID
        self.access_token = access_token or config.FYERS_ACCESS_TOKEN
        self.ws_url = config.FYERS_WEBSOCKET_URL

        if not self.app_id or not self.access_token:
            raise ValueError("App ID and Access Token are required")

        self.ws = None
        self.is_connected = False
        self.subscribed_symbols = []
        self.data_callback = None
        self.error_callback = None
        self.thread = None

    def connect(self) -> bool:
        """
        Establish WebSocket connection

        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Create WebSocket connection
            self.ws = websocket.WebSocketApp(
                self.ws_url,
                on_open=self._on_open,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close
            )

            # Run WebSocket in separate thread
            self.thread = threading.Thread(target=self._run_websocket)
            self.thread.daemon = True
            self.thread.start()

            # Wait for connection
            timeout = 10
            start_time = time.time()
            while not self.is_connected and (time.time() - start_time) < timeout:
                time.sleep(0.1)

            return self.is_connected
        except Exception as e:
            logger.error(f"Error connecting to WebSocket: {str(e)}")
            return False

    def _run_websocket(self):
        """Run WebSocket connection"""
        try:
            self.ws.run_forever()
        except Exception as e:
            logger.error(f"WebSocket error: {str(e)}")

    def _on_open(self, ws):
        """Called when WebSocket connection is opened"""
        logger.info("WebSocket connection opened")

        # Authenticate
        auth_message = {
            "T": "SUB_AUTH",
            "SLIST": [f"{self.app_id}:{self.access_token}"]
        }
        ws.send(json.dumps(auth_message))

    def _on_message(self, ws, message):
        """Called when message is received from WebSocket"""
        try:
            data = json.loads(message)

            # Check for authentication success
            if data.get('T') == 'AUTH_SUCCESS':
                self.is_connected = True
                logger.info("Authentication successful")
            elif data.get('T') == 'AUTH_FAILED':
                logger.error("Authentication failed")
                self.is_connected = False
            else:
                # Call data callback if set
                if self.data_callback:
                    self.data_callback(data)
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")

    def _on_error(self, ws, error):
        """Called when WebSocket error occurs"""
        logger.error(f"WebSocket error: {error}")
        if self.error_callback:
            self.error_callback(error)

    def _on_close(self, ws, close_status_code, close_msg):
        """Called when WebSocket connection is closed"""
        logger.info(f"WebSocket connection closed: {close_status_code} - {close_msg}")
        self.is_connected = False

    def subscribe(self, symbols: List[str]):
        """
        Subscribe to symbols for real-time data

        Args:
            symbols: List of symbol strings to subscribe
        """
        if not self.is_connected:
            logger.error("Not connected to WebSocket")
            return

        try:
            subscribe_message = {
                "T": "SUB_L2",
                "L2LIST": symbols,
                "SUB_T": 1
            }
            self.ws.send(json.dumps(subscribe_message))
            self.subscribed_symbols.extend(symbols)
            logger.info(f"Subscribed to {len(symbols)} symbols")
        except Exception as e:
            logger.error(f"Error subscribing to symbols: {str(e)}")

    def unsubscribe(self, symbols: List[str]):
        """
        Unsubscribe from symbols

        Args:
            symbols: List of symbol strings to unsubscribe
        """
        if not self.is_connected:
            logger.error("Not connected to WebSocket")
            return

        try:
            unsubscribe_message = {
                "T": "UNSUB_L2",
                "L2LIST": symbols
            }
            self.ws.send(json.dumps(unsubscribe_message))
            self.subscribed_symbols = [s for s in self.subscribed_symbols if s not in symbols]
            logger.info(f"Unsubscribed from {len(symbols)} symbols")
        except Exception as e:
            logger.error(f"Error unsubscribing from symbols: {str(e)}")

    def set_data_callback(self, callback: Callable):
        """
        Set callback function for data updates

        Args:
            callback: Function to call when data is received
        """
        self.data_callback = callback

    def set_error_callback(self, callback: Callable):
        """
        Set callback function for errors

        Args:
            callback: Function to call when error occurs
        """
        self.error_callback = callback

    def disconnect(self):
        """Close WebSocket connection"""
        if self.ws:
            self.ws.close()
        self.is_connected = False
        logger.info("WebSocket disconnected")

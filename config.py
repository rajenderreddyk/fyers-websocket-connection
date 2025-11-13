"""
Configuration module for Fyers WebSocket connection
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Fyers API credentials
FYERS_APP_ID = os.getenv('FYERS_APP_ID', '')
FYERS_ACCESS_TOKEN = os.getenv('FYERS_ACCESS_TOKEN', '')

# API endpoints
FYERS_BASE_URL = 'https://api-t1.fyers.in/api/v3'
FYERS_WEBSOCKET_URL = 'wss://api-t1.fyers.in/socket/v3/dataSock'

# Logging configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

def validate_config():
    """Validate that required configuration is present"""
    if not FYERS_APP_ID:
        raise ValueError("FYERS_APP_ID not set in environment variables")
    if not FYERS_ACCESS_TOKEN:
        raise ValueError("FYERS_ACCESS_TOKEN not set in environment variables")
    return True

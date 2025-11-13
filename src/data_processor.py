import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class DataProcessor:
    """Processes and stores option chain data."""

    def __init__(self, save_to_file: bool = False, output_dir: str = "data"):
        """Initialize data processor.

        Args:
            save_to_file: Whether to save data to files
            output_dir: Directory to save data files
        """
        self.save_to_file = save_to_file
        self.output_dir = Path(output_dir)

        if self.save_to_file:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Data will be saved to {self.output_dir}")

    def process_option_chain_data(self, data: Dict[str, Any]):
        """Process fetched option chain data.

        Args:
            data: Dictionary containing option chain data for all symbols
        """
        timestamp = datetime.now()
        processed_data = {
            "timestamp": timestamp.isoformat(),
            "fetch_time": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "symbols": {}
        }

        for symbol, chain_data in data.items():
            if chain_data:
                processed_symbol_data = self._process_symbol_data(symbol, chain_data)
                processed_data["symbols"][symbol] = processed_symbol_data
            else:
                logger.warning(f"No data for symbol: {symbol}")
                processed_data["symbols"][symbol] = None

        # Display summary
        self._display_summary(processed_data)

        # Save to file if enabled
        if self.save_to_file:
            self._save_to_file(processed_data, timestamp)

        return processed_data

    def _process_symbol_data(self, symbol: str, chain_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process data for a single symbol.

        Args:
            symbol: Trading symbol
            chain_data: Raw option chain data

        Returns:
            Processed option chain data
        """
        processed = {
            "symbol": symbol,
            "raw_data": chain_data,
            "summary": {}
        }

        # Extract summary information
        try:
            if isinstance(chain_data, dict):
                # Count call and put options
                options = chain_data.get("optionsChain", []) or chain_data.get("options", [])
                if options:
                    calls = [opt for opt in options if opt.get("option_type") == "CE"]
                    puts = [opt for opt in options if opt.get("option_type") == "PE"]

                    processed["summary"] = {
                        "total_contracts": len(options),
                        "call_options": len(calls),
                        "put_options": len(puts)
                    }

                    # Get underlying price if available
                    if "underlying_price" in chain_data:
                        processed["summary"]["underlying_price"] = chain_data["underlying_price"]

        except Exception as e:
            logger.error(f"Error processing symbol data for {symbol}: {str(e)}")

        return processed

    def _display_summary(self, processed_data: Dict[str, Any]):
        """Display a summary of processed data.

        Args:
            processed_data: Processed option chain data
        """
        print(f"\n{'='*70}")
        print(f"OPTION CHAIN DATA SUMMARY")
        print(f"{'='*70}")
        print(f"Fetch Time: {processed_data['fetch_time']}")
        print(f"Total Symbols: {len(processed_data['symbols'])}")
        print(f"{'='*70}\n")

        for symbol, symbol_data in processed_data["symbols"].items():
            if symbol_data and "summary" in symbol_data:
                summary = symbol_data["summary"]
                print(f"Symbol: {symbol}")

                if summary:
                    if "underlying_price" in summary:
                        print(f"  Underlying Price: {summary['underlying_price']}")
                    if "total_contracts" in summary:
                        print(f"  Total Contracts: {summary['total_contracts']}")
                        print(f"  Call Options: {summary.get('call_options', 'N/A')}")
                        print(f"  Put Options: {summary.get('put_options', 'N/A')}")
                else:
                    print(f"  No summary data available")
                print()
            else:
                print(f"Symbol: {symbol}")
                print(f"  Status: No data received\n")

        print(f"{'='*70}\n")

    def _save_to_file(self, data: Dict[str, Any], timestamp: datetime):
        """Save data to a JSON file.

        Args:
            data: Data to save
            timestamp: Timestamp for filename
        """
        try:
            filename = f"option_chain_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
            filepath = self.output_dir / filename

            with open(filepath, "w") as f:
                json.dump(data, f, indent=2)

            logger.info(f"Data saved to {filepath}")
            print(f"Data saved to: {filepath}")

        except Exception as e:
            logger.error(f"Failed to save data to file: {str(e)}")

    def process_websocket_message(self, message: Dict[str, Any]):
        """Process real-time WebSocket messages.

        Args:
            message: WebSocket message data
        """
        # Extract relevant information from the message
        try:
            symbol = message.get("symbol", "Unknown")
            ltp = message.get("ltp", 0)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            print(f"[{timestamp}] {symbol} - LTP: {ltp}")

        except Exception as e:
            logger.error(f"Error processing WebSocket message: {str(e)}")

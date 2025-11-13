import logging
from typing import Callable, Dict, Any, Optional, List
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from src.option_chain import OptionChainFetcher

logger = logging.getLogger(__name__)


class OptionChainScheduler:
    """Schedules periodic fetching of option chain data."""

    def __init__(
        self,
        option_chain_fetcher: OptionChainFetcher,
        interval_seconds: int = 300,
        on_data_callback: Optional[Callable] = None
    ):
        """Initialize the scheduler.

        Args:
            option_chain_fetcher: OptionChainFetcher instance
            interval_seconds: Interval in seconds between fetches (default: 300 = 5 minutes)
            on_data_callback: Optional callback function to process fetched data
        """
        self.option_chain_fetcher = option_chain_fetcher
        self.interval_seconds = interval_seconds
        self.on_data_callback = on_data_callback or self._default_data_handler
        self.scheduler = BackgroundScheduler()
        self.symbols = []
        self.strike_count = 10

    def _default_data_handler(self, data: Dict[str, Any]):
        """Default handler for fetched option chain data.

        Args:
            data: Dictionary containing option chain data for all symbols
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        logger.info(f"[{timestamp}] Fetched option chain data for {len(data)} symbols")

        for symbol, chain_data in data.items():
            if chain_data:
                logger.info(f"Symbol: {symbol} - Data received")
                print(f"\n{'='*60}")
                print(f"Option Chain Data - {symbol}")
                print(f"Timestamp: {timestamp}")
                print(f"{'='*60}")

                # Print a summary of the option chain
                if isinstance(chain_data, dict):
                    if "optionsChain" in chain_data:
                        options = chain_data["optionsChain"]
                        print(f"Total option contracts: {len(options)}")
                    elif "options" in chain_data:
                        options = chain_data["options"]
                        print(f"Total option contracts: {len(options)}")

                # Print the full data (could be large)
                # Uncomment if you want to see full details
                # import json
                # print(json.dumps(chain_data, indent=2))
            else:
                logger.warning(f"No data received for {symbol}")

    def _fetch_and_process(self):
        """Fetch option chain data and process it."""
        try:
            logger.info(f"Starting scheduled fetch for {len(self.symbols)} symbols")
            data = self.option_chain_fetcher.get_all_active_contracts(
                symbols=self.symbols,
                strike_count=self.strike_count
            )
            self.on_data_callback(data)
        except Exception as e:
            logger.error(f"Error during scheduled fetch: {str(e)}")

    def start(
        self,
        symbols: List[str],
        strike_count: int = 10,
        run_immediately: bool = True
    ):
        """Start the scheduler.

        Args:
            symbols: List of symbols to fetch option chains for
            strike_count: Number of strikes above and below ATM
            run_immediately: Whether to run the first fetch immediately
        """
        if not symbols:
            logger.warning("No symbols provided to scheduler")
            return

        self.symbols = symbols
        self.strike_count = strike_count

        # Add job to scheduler
        self.scheduler.add_job(
            func=self._fetch_and_process,
            trigger=IntervalTrigger(seconds=self.interval_seconds),
            id="option_chain_fetch",
            name=f"Fetch option chains every {self.interval_seconds} seconds",
            replace_existing=True
        )

        # Start the scheduler
        self.scheduler.start()
        logger.info(
            f"Scheduler started: fetching option chains every {self.interval_seconds} "
            f"seconds for {len(symbols)} symbols"
        )

        # Run immediately if requested
        if run_immediately:
            logger.info("Running initial fetch immediately")
            self._fetch_and_process()

    def stop(self):
        """Stop the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")

    def pause(self):
        """Pause the scheduler."""
        if self.scheduler.running:
            self.scheduler.pause()
            logger.info("Scheduler paused")

    def resume(self):
        """Resume the scheduler."""
        if self.scheduler.running:
            self.scheduler.resume()
            logger.info("Scheduler resumed")

    def update_interval(self, new_interval_seconds: int):
        """Update the fetch interval.

        Args:
            new_interval_seconds: New interval in seconds
        """
        self.interval_seconds = new_interval_seconds

        # Reschedule the job with new interval
        self.scheduler.reschedule_job(
            job_id="option_chain_fetch",
            trigger=IntervalTrigger(seconds=new_interval_seconds)
        )
        logger.info(f"Scheduler interval updated to {new_interval_seconds} seconds")

    def get_next_run_time(self) -> Optional[datetime]:
        """Get the next scheduled run time.

        Returns:
            datetime object of next run time or None if not scheduled
        """
        job = self.scheduler.get_job("option_chain_fetch")
        if job:
            return job.next_run_time
        return None

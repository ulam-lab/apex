"""
Historical Data Collector for ML Training

Fetches historical OHLCV data from Binance for model training.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
import requests

logger = logging.getLogger(__name__)


class HistoricalDataCollector:
    """Collect historical cryptocurrency data from Binance."""

    def __init__(self, base_url: str = "https://api.binance.com"):
        """
        Initialize the data collector.

        Args:
            base_url: Binance API base URL
        """
        self.base_url = base_url
        self.endpoint = f"{base_url}/api/v3/klines"

    def fetch_historical_data(
        self,
        symbol: str = "BTCUSDT",
        interval: str = "1h",
        days: int = 365,
        limit: int = 1000,
    ) -> pd.DataFrame:
        """
        Fetch historical OHLCV data from Binance.

        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')
            interval: Candlestick interval ('1m', '5m', '15m', '1h', '4h', '1d')
            days: Number of days of historical data to fetch
            limit: Maximum number of candles per request (max 1000)

        Returns:
            DataFrame with OHLCV data
        """
        logger.info(
            f"Fetching {days} days of historical data for {symbol} ({interval} interval)"
        )

        # Calculate timestamps
        end_time = datetime.now()
        start_time = end_time - timedelta(days=days)

        all_data = []
        current_start = start_time

        while current_start < end_time:
            params = {
                "symbol": symbol,
                "interval": interval,
                "startTime": int(current_start.timestamp() * 1000),
                "limit": limit,
            }

            try:
                response = requests.get(self.endpoint, params=params)
                response.raise_for_status()
                data = response.json()

                if not data:
                    break

                all_data.extend(data)

                # Update start time for next request
                last_timestamp = data[-1][0]
                current_start = datetime.fromtimestamp(last_timestamp / 1000) + timedelta(
                    seconds=1
                )

                logger.info(f"Fetched {len(data)} candles, total: {len(all_data)}")

                # Avoid rate limiting
                if len(data) < limit:
                    break

            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching data: {e}")
                break

        # Convert to DataFrame
        df = self._process_klines(all_data)

        logger.info(
            f"Successfully collected {len(df)} candles from {df.index[0]} to {df.index[-1]}"
        )

        return df

    def _process_klines(self, klines: list) -> pd.DataFrame:
        """
        Process raw klines data into a DataFrame.

        Args:
            klines: Raw klines data from Binance API

        Returns:
            Processed DataFrame with OHLCV data
        """
        if not klines:
            return pd.DataFrame()

        df = pd.DataFrame(
            klines,
            columns=[
                "timestamp",
                "open",
                "high",
                "low",
                "close",
                "volume",
                "close_time",
                "quote_volume",
                "trades",
                "taker_buy_base",
                "taker_buy_quote",
                "ignore",
            ],
        )

        # Convert to appropriate types
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        df.set_index("timestamp", inplace=True)

        # Convert price columns to float
        for col in ["open", "high", "low", "close", "volume"]:
            df[col] = df[col].astype(float)

        # Keep only OHLCV columns
        df = df[["open", "high", "low", "close", "volume"]]

        # Remove duplicates
        df = df[~df.index.duplicated(keep="first")]

        return df

    def save_data(self, df: pd.DataFrame, filename: str = "data/historical_data.csv"):
        """
        Save historical data to CSV file.

        Args:
            df: DataFrame to save
            filename: Output file path
        """
        import os

        os.makedirs(os.path.dirname(filename), exist_ok=True)
        df.to_csv(filename)
        logger.info(f"Saved {len(df)} records to {filename}")

    def load_data(self, filename: str = "data/historical_data.csv") -> Optional[pd.DataFrame]:
        """
        Load historical data from CSV file.

        Args:
            filename: Input file path

        Returns:
            DataFrame with historical data, or None if file doesn't exist
        """
        import os

        if not os.path.exists(filename):
            logger.warning(f"File {filename} not found")
            return None

        df = pd.read_csv(filename, index_col=0, parse_dates=True)
        logger.info(f"Loaded {len(df)} records from {filename}")
        return df


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # Collect data
    collector = HistoricalDataCollector()
    df = collector.fetch_historical_data(symbol="BTCUSDT", interval="1h", days=365)

    # Save data
    collector.save_data(df, "data/btc_historical_1h_365d.csv")

    print(f"\nData shape: {df.shape}")
    print(f"\nFirst few rows:\n{df.head()}")
    print(f"\nLast few rows:\n{df.tail()}")
    print(f"\nData info:\n{df.info()}")

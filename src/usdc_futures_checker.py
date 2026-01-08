#!/usr/bin/env python3
"""
USDC Futures Checker for Apex

This module checks for USDC futures pairs on Binance and provides
analysis of their trading characteristics.
"""

import logging
import sys
from datetime import datetime
from typing import Dict, List, Optional

# Add src to path
sys.path.append("src")

from config import get_binance_keys
from trading.exchanges.base_exchange import ExchangeFacade
from trading.exchanges.exchange_factory import create_binance_exchange

logger = logging.getLogger(__name__)


class USDCFuturesChecker:
    """
    Checker for USDC futures pairs on Binance.
    """

    def __init__(self):
        """Initialize the USDC futures checker."""
        self.exchange: Optional[ExchangeFacade] = None
        self.usdc_pairs: List[str] = []
        self.pair_analysis: Dict[str, Dict] = {}

    def initialize_exchange(self) -> None:
        """Initialize exchange connection."""
        try:
            logger.info("🔗 Initializing Binance exchange connection...")

            # Get API keys
            api_key, secret_key = get_binance_keys(use_testnet=None)

            # Create exchange
            self.exchange = create_binance_exchange(
                api_key=api_key, secret_key=secret_key, testnet=None, futures=True
            )

            logger.info("✅ Exchange connection established!")

        except Exception as e:
            logger.error(f"Failed to initialize exchange: {e}")
            raise

    def find_usdc_pairs(self) -> List[str]:
        """
        Find all USDC futures pairs.

        Returns:
            List of USDC futures pairs
        """
        try:
            logger.info("🔍 Searching for USDC futures pairs...")

            if not self.exchange:
                raise ValueError("Exchange not initialized")

            # Get all markets
            markets = self.exchange.adapter.get_markets()

            # Filter USDC pairs
            usdc_pairs = []
            for market in markets:
                if market.endswith("USDC"):
                    usdc_pairs.append(market)

            self.usdc_pairs = sorted(usdc_pairs)

            logger.info(f"Found {len(self.usdc_pairs)} USDC futures pairs")
            return self.usdc_pairs

        except Exception as e:
            logger.error(f"Failed to find USDC pairs: {e}")
            raise

    def analyze_pair(self, symbol: str) -> Dict:
        """
        Analyze a specific USDC futures pair.

        Args:
            symbol: Trading symbol (e.g., 'BTCUSDC')

        Returns:
            Analysis dictionary
        """
        try:
            logger.info(f"📊 Analyzing {symbol}...")

            if not self.exchange:
                raise ValueError("Exchange not initialized")

            # Get ticker information
            ticker = self.exchange.adapter.get_ticker(symbol)

            # Get fees
            fees = self.exchange.adapter.get_fees(symbol)

            # Calculate analysis
            analysis = {
                "symbol": symbol,
                "base_asset": symbol.replace("USDC", ""),
                "quote_asset": "USDC",
                "current_price": ticker.last_price,
                "price_change_24h": ticker.change_24h,
                "volume_24h": ticker.volume_24h,
                "high_24h": ticker.high_24h,
                "low_24h": ticker.low_24h,
                "maker_fee": fees.maker_fee,
                "taker_fee": fees.taker_fee,
                "timestamp": datetime.now(),
                "analysis": {
                    "volatility": self._calculate_volatility(ticker),
                    "liquidity_score": self._calculate_liquidity_score(ticker),
                    "trading_activity": self._calculate_trading_activity(ticker),
                    "fee_efficiency": self._calculate_fee_efficiency(fees),
                },
            }

            self.pair_analysis[symbol] = analysis
            return analysis

        except Exception as e:
            logger.error(f"Failed to analyze {symbol}: {e}")
            return {"symbol": symbol, "error": str(e), "timestamp": datetime.now()}

    def analyze_all_pairs(self) -> Dict[str, Dict]:
        """
        Analyze all USDC futures pairs.

        Returns:
            Dictionary of all pair analyses
        """
        try:
            logger.info("🔍 Analyzing all USDC futures pairs...")

            if not self.usdc_pairs:
                self.find_usdc_pairs()

            for symbol in self.usdc_pairs:
                self.analyze_pair(symbol)

            logger.info(f"✅ Analyzed {len(self.pair_analysis)} pairs")
            return self.pair_analysis

        except Exception as e:
            logger.error(f"Failed to analyze all pairs: {e}")
            raise

    def get_best_pairs(self, criteria: str = "volume", limit: int = 10) -> List[Dict]:
        """
        Get best USDC pairs based on criteria.

        Args:
            criteria: Sorting criteria ('volume', 'volatility', 'liquidity', 'fee_efficiency')
            limit: Number of pairs to return

        Returns:
            List of best pairs
        """
        try:
            if not self.pair_analysis:
                self.analyze_all_pairs()

            # Filter out pairs with errors
            valid_pairs = [
                analysis
                for analysis in self.pair_analysis.values()
                if "error" not in analysis
            ]

            if not valid_pairs:
                return []

            # Sort by criteria
            if criteria == "volume":
                sorted_pairs = sorted(
                    valid_pairs, key=lambda x: x["volume_24h"], reverse=True
                )
            elif criteria == "volatility":
                sorted_pairs = sorted(
                    valid_pairs, key=lambda x: x["analysis"]["volatility"], reverse=True
                )
            elif criteria == "liquidity":
                sorted_pairs = sorted(
                    valid_pairs,
                    key=lambda x: x["analysis"]["liquidity_score"],
                    reverse=True,
                )
            elif criteria == "fee_efficiency":
                sorted_pairs = sorted(
                    valid_pairs,
                    key=lambda x: x["analysis"]["fee_efficiency"],
                    reverse=True,
                )
            else:
                sorted_pairs = valid_pairs

            return sorted_pairs[:limit]

        except Exception as e:
            logger.error(f"Failed to get best pairs: {e}")
            return []

    def generate_report(self) -> str:
        """
        Generate a comprehensive report of USDC futures analysis.

        Returns:
            Formatted report string
        """
        try:
            if not self.pair_analysis:
                self.analyze_all_pairs()

            report = []
            report.append("=" * 80)
            report.append("📊 USDC FUTURES ANALYSIS REPORT")
            report.append("=" * 80)
            report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            report.append(f"Total USDC Pairs: {len(self.usdc_pairs)}")
            report.append("")

            # Summary statistics
            valid_pairs = [p for p in self.pair_analysis.values() if "error" not in p]
            if valid_pairs:
                total_volume = sum(p["volume_24h"] for p in valid_pairs)
                avg_volatility = sum(
                    p["analysis"]["volatility"] for p in valid_pairs
                ) / len(valid_pairs)
                avg_liquidity = sum(
                    p["analysis"]["liquidity_score"] for p in valid_pairs
                ) / len(valid_pairs)

                report.append("📈 SUMMARY STATISTICS:")
                report.append(f"Total 24h Volume: {total_volume:,.0f} USDC")
                report.append(f"Average Volatility: {avg_volatility:.2f}%")
                report.append(f"Average Liquidity Score: {avg_liquidity:.2f}")
                report.append("")

            # Top pairs by volume
            top_volume = self.get_best_pairs("volume", 5)
            if top_volume:
                report.append("🔥 TOP 5 BY VOLUME:")
                for i, pair in enumerate(top_volume, 1):
                    report.append(
                        f"{i}. {pair['symbol']}: {pair['volume_24h']:,.0f} USDC (${pair['current_price']:.2f})"
                    )
                report.append("")

            # Top pairs by volatility
            top_volatility = self.get_best_pairs("volatility", 5)
            if top_volatility:
                report.append("📊 TOP 5 BY VOLATILITY:")
                for i, pair in enumerate(top_volatility, 1):
                    report.append(
                        f"{i}. {pair['symbol']}: {pair['analysis']['volatility']:.2f}%"
                    )
                report.append("")

            # Top pairs by liquidity
            top_liquidity = self.get_best_pairs("liquidity", 5)
            if top_liquidity:
                report.append("💧 TOP 5 BY LIQUIDITY:")
                for i, pair in enumerate(top_liquidity, 1):
                    report.append(
                        f"{i}. {pair['symbol']}: {pair['analysis']['liquidity_score']:.2f}"
                    )
                report.append("")

            # All pairs table
            report.append("📋 ALL USDC FUTURES PAIRS:")
            report.append("-" * 80)
            report.append(
                f"{'Symbol':<12} {'Price':<12} {'24h Chg':<10} {'Volume':<15} {'Volatility':<12} {'Liquidity':<10}"
            )
            report.append("-" * 80)

            for symbol in sorted(self.pair_analysis.keys()):
                analysis = self.pair_analysis[symbol]
                if "error" not in analysis:
                    report.append(
                        f"{analysis['symbol']:<12} "
                        f"${analysis['current_price']:<11.2f} "
                        f"{analysis['price_change_24h']:<9.2f}% "
                        f"{analysis['volume_24h']:<14,.0f} "
                        f"{analysis['analysis']['volatility']:<11.2f}% "
                        f"{analysis['analysis']['liquidity_score']:<9.2f}"
                    )

            report.append("=" * 80)

            return "\n".join(report)

        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
            return f"Error generating report: {e}"

    def _calculate_volatility(self, ticker) -> float:
        """Calculate price volatility."""
        try:
            if ticker.high_24h and ticker.low_24h and ticker.high_24h > 0:
                return ((ticker.high_24h - ticker.low_24h) / ticker.high_24h) * 100
            return 0.0
        except Exception:
            return 0.0

    def _calculate_liquidity_score(self, ticker) -> float:
        """Calculate liquidity score based on volume and price."""
        try:
            if ticker.volume_24h and ticker.last_price and ticker.last_price > 0:
                # Normalize by price to get volume in base asset
                base_volume = ticker.volume_24h / ticker.last_price
                return min(base_volume / 1000, 10.0)  # Cap at 10.0
            return 0.0
        except Exception:
            return 0.0

    def _calculate_trading_activity(self, ticker) -> float:
        """Calculate trading activity score."""
        try:
            if ticker.volume_24h:
                return min(ticker.volume_24h / 1000000, 10.0)  # Cap at 10.0
            return 0.0
        except Exception:
            return 0.0

    def _calculate_fee_efficiency(self, fees) -> float:
        """Calculate fee efficiency score (lower is better)."""
        try:
            avg_fee = (fees.maker_fee + fees.taker_fee) / 2
            return max(10.0 - (avg_fee * 10000), 0.0)  # Invert and scale
        except Exception:
            return 0.0


def main():
    """Main function to run USDC futures checker."""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    try:
        # Create checker
        checker = USDCFuturesChecker()

        # Initialize exchange
        checker.initialize_exchange()

        # Find USDC pairs
        usdc_pairs = checker.find_usdc_pairs()

        # Generate and display report
        report = checker.generate_report()
        print(report)

        # Save report to file
        with open("usdc_futures_report.txt", "w", encoding="utf-8") as f:
            f.write(report)

        logger.info("✅ USDC futures analysis completed!")
        logger.info("📄 Report saved to: usdc_futures_report.txt")

    except Exception as e:
        logger.error(f"Failed to run USDC futures checker: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

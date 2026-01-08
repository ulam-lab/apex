"""
Wallet Checker - Comprehensive Portfolio Status

This script provides detailed wallet and portfolio information including:
- Account balances
- Open positions
- Order history
- P&L analysis
- Risk metrics
"""

import logging
from datetime import datetime
from typing import Dict, List, Any

from trading.exchanges.exchange_factory import create_binance_exchange
from trading.exchanges.base_exchange import BalanceInfo

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class WalletChecker:
    """Comprehensive wallet and portfolio checker."""

    def __init__(self):
        """Initialize wallet checker."""
        self.exchange = None
        self.account_info = {}
        self.positions = []
        self.orders = []
        self.balances = {}

    def initialize_exchange(self) -> bool:
        """Initialize exchange connection."""
        try:
            logger.info("🔗 Initializing Binance exchange connection...")
            
            # Debug: Check if .env file exists
            import os
            env_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
            logger.info(f"🔍 Looking for .env file: {env_file}")
            if os.path.exists(env_file):
                logger.info("✅ .env file found")
                # Read and log .env content (without sensitive data)
                with open(env_file, 'r') as f:
                    env_content = f.read()
                    # Log non-sensitive parts
                    lines = env_content.split('\n')
                    for line in lines:
                        if line.strip() and not line.startswith('#'):
                            if 'API_KEY' in line or 'SECRET' in line:
                                # Mask sensitive data
                                parts = line.split('=')
                                if len(parts) == 2:
                                    key = parts[0].strip()
                                    value = parts[1].strip()
                                    if value:
                                        masked_value = value[:4] + '*' * (len(value) - 8) + value[-4:] if len(value) > 8 else '***'
                                        logger.info(f"🔑 {key}={masked_value}")
                            else:
                                logger.info(f"📝 {line.strip()}")
            else:
                logger.warning("⚠️ .env file not found!")
            
            # Debug: Check environment variables
            from config import get_config, get_binance_keys
            try:
                app_config = get_config()
                logger.info(f"📊 Config loaded - use_testnet: {app_config.binance.use_testnet}")
                
                # Get production keys
                prod_api_key, prod_secret_key = get_binance_keys(use_testnet=False)
                logger.info(f"🔑 Production API Key: {'Set' if prod_api_key else 'Not set'}")
                logger.info(f"🔑 Production Secret Key: {'Set' if prod_secret_key else 'Not set'}")
                
                # Get testnet keys
                test_api_key, test_secret_key = get_binance_keys(use_testnet=True)
                logger.info(f"🔑 Testnet API Key: {'Set' if test_api_key else 'Not set'}")
                logger.info(f"🔑 Testnet Secret Key: {'Set' if test_secret_key else 'Not set'}")
                
            except Exception as e:
                logger.error(f"❌ Failed to load config: {e}")
            
            # Use production (testnet=False) for wallet checking
            self.exchange = create_binance_exchange(
                testnet=False,  # Changed from True to False for production
                futures=True
            )
            logger.info("✅ Exchange connection established!")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to initialize exchange: {e}")
            return False

    def get_account_info(self) -> Dict[str, Any]:
        """Get comprehensive account information."""
        try:
            logger.info("📊 Getting account information...")
            
            # Get account info from exchange
            account_info = self.exchange.adapter.get_account_info()
            
            # Get all balances
            balances = {}
            for asset in account_info.get("assets", []):
                asset_name = asset["asset"]
                balance = BalanceInfo(
                    currency=asset_name,
                    free=float(asset.get("availableBalance", 0)),
                    used=float(asset.get("initialMargin", 0)),
                    total=float(asset.get("walletBalance", 0)),
                    timestamp=datetime.now()
                )
                balances[asset_name] = balance

            self.account_info = {
                "total_wallet_balance": account_info.get("totalWalletBalance", 0),
                "total_unrealized_pnl": account_info.get("totalUnrealizedProfit", 0),
                "total_margin_balance": account_info.get("totalMarginBalance", 0),
                "total_position_initial_margin": account_info.get("totalPositionInitialMargin", 0),
                "total_open_order_initial_margin": account_info.get("totalOpenOrderInitialMargin", 0),
                "total_cross_wallet_balance": account_info.get("totalCrossWalletBalance", 0),
                "total_cross_unrealized_pnl": account_info.get("totalCrossUnrealizedProfit", 0),
                "available_balance": account_info.get("availableBalance", 0),
                "max_withdraw_amount": account_info.get("maxWithdrawAmount", 0),
                "update_time": datetime.now()
            }
            
            self.balances = balances
            return self.account_info

        except Exception as e:
            logger.error(f"Failed to get account info: {e}")
            return {}

    def get_positions(self) -> List[Dict[str, Any]]:
        """Get all open positions."""
        try:
            logger.info("📈 Getting open positions...")
            
            positions = self.exchange.adapter.get_positions()
            
            self.positions = []
            for position in positions:
                if float(position.get("positionAmt", 0)) != 0:  # Only non-zero positions
                    pos_info = {
                        "symbol": position["symbol"],
                        "side": "long" if float(position["positionAmt"]) > 0 else "short",
                        "size": abs(float(position["positionAmt"])),
                        "entry_price": float(position["entryPrice"]),
                        "mark_price": float(position["markPrice"]),
                        "unrealized_pnl": float(position["unRealizedProfit"]),
                        "liquidation_price": float(position["liquidationPrice"]),
                        "leverage": int(position["leverage"]),
                        "margin_type": position["marginType"],
                        "isolated_margin": float(position["isolatedMargin"]),
                        "update_time": datetime.now()
                    }
                    self.positions.append(pos_info)

            return self.positions

        except Exception as e:
            logger.error(f"Failed to get positions: {e}")
            return []

    def get_open_orders(self) -> List[Dict[str, Any]]:
        """Get all open orders."""
        try:
            logger.info("📋 Getting open orders...")
            
            orders = self.exchange.adapter.get_orders()
            
            self.orders = []
            for order in orders:
                order_info = {
                    "order_id": order.order_id,
                    "symbol": order.symbol,
                    "side": order.side,
                    "type": order.type,
                    "amount": order.amount,
                    "price": order.price,
                    "status": order.status,
                    "time": order.time,
                    "update_time": datetime.now()
                }
                self.orders.append(order_info)

            return self.orders

        except Exception as e:
            logger.error(f"Failed to get orders: {e}")
            return []

    def calculate_portfolio_metrics(self) -> Dict[str, Any]:
        """Calculate comprehensive portfolio metrics."""
        try:
            logger.info("📊 Calculating portfolio metrics...")
            
            # Calculate total portfolio value
            total_balance = float(self.account_info.get("total_wallet_balance", 0))
            total_unrealized_pnl = float(self.account_info.get("total_unrealized_pnl", 0))
            total_portfolio_value = total_balance + total_unrealized_pnl

            # Calculate position metrics
            total_position_value = 0
            total_unrealized_pnl_positions = 0
            long_positions = 0
            short_positions = 0
            
            for position in self.positions:
                position_value = position["size"] * position["mark_price"]
                total_position_value += position_value
                total_unrealized_pnl_positions += position["unrealized_pnl"]
                
                if position["side"] == "long":
                    long_positions += 1
                else:
                    short_positions += 1

            # Calculate risk metrics
            total_margin_used = float(self.account_info.get("total_position_initial_margin", 0))
            margin_ratio = (total_margin_used / total_balance * 100) if total_balance > 0 else 0

            # Calculate P&L metrics
            total_pnl_percentage = (total_unrealized_pnl / total_balance * 100) if total_balance > 0 else 0

            metrics = {
                "portfolio_summary": {
                    "total_balance": total_balance,
                    "total_unrealized_pnl": total_unrealized_pnl,
                    "total_portfolio_value": total_portfolio_value,
                    "total_position_value": total_position_value,
                    "available_balance": float(self.account_info.get("available_balance", 0)),
                    "max_withdraw_amount": float(self.account_info.get("max_withdraw_amount", 0))
                },
                "position_summary": {
                    "total_positions": len(self.positions),
                    "long_positions": long_positions,
                    "short_positions": short_positions,
                    "total_unrealized_pnl_positions": total_unrealized_pnl_positions
                },
                "risk_metrics": {
                    "margin_ratio_percent": margin_ratio,
                    "total_margin_used": total_margin_used,
                    "margin_balance": float(self.account_info.get("total_margin_balance", 0)),
                    "cross_wallet_balance": float(self.account_info.get("total_cross_wallet_balance", 0))
                },
                "pnl_metrics": {
                    "total_pnl_percentage": total_pnl_percentage,
                    "unrealized_pnl_percentage": (total_unrealized_pnl_positions / total_balance * 100) if total_balance > 0 else 0
                },
                "order_summary": {
                    "total_open_orders": len(self.orders),
                    "buy_orders": len([o for o in self.orders if o["side"] == "buy"]),
                    "sell_orders": len([o for o in self.orders if o["side"] == "sell"])
                }
            }

            return metrics

        except Exception as e:
            logger.error(f"Failed to calculate portfolio metrics: {e}")
            return {}

    def display_wallet_status(self) -> None:
        """Display comprehensive wallet status."""
        try:
            logger.info("=" * 80)
            logger.info("💰 WALLET STATUS REPORT")
            logger.info("=" * 80)
            logger.info(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info("")

            # Get all data
            account_info = self.get_account_info()
            positions = self.get_positions()
            orders = self.get_open_orders()
            metrics = self.calculate_portfolio_metrics()

            # Display Portfolio Summary
            logger.info("📊 PORTFOLIO SUMMARY")
            logger.info("-" * 40)
            portfolio = metrics.get("portfolio_summary", {})
            logger.info(f"Total Balance: {portfolio.get('total_balance', 0):.2f} USDT")
            logger.info(f"Unrealized P&L: {portfolio.get('total_unrealized_pnl', 0):.2f} USDT")
            logger.info(f"Portfolio Value: {portfolio.get('total_portfolio_value', 0):.2f} USDT")
            logger.info(f"Available Balance: {portfolio.get('available_balance', 0):.2f} USDT")
            logger.info(f"Max Withdraw: {portfolio.get('max_withdraw_amount', 0):.2f} USDT")
            logger.info("")

            # Display Balances
            logger.info("💳 ACCOUNT BALANCES")
            logger.info("-" * 40)
            for currency, balance in self.balances.items():
                if balance.total > 0 or balance.free > 0:
                    logger.info(f"{currency}:")
                    logger.info(f"  Total: {balance.total:.6f}")
                    logger.info(f"  Free: {balance.free:.6f}")
                    logger.info(f"  Used: {balance.used:.6f}")
            logger.info("")

            # Display Positions
            if positions:
                logger.info("📈 OPEN POSITIONS")
                logger.info("-" * 40)
                for pos in positions:
                    logger.info(f"Symbol: {pos['symbol']}")
                    logger.info(f"Side: {pos['side'].upper()}")
                    logger.info(f"Size: {pos['size']:.6f}")
                    logger.info(f"Entry Price: {pos['entry_price']:.2f}")
                    logger.info(f"Mark Price: {pos['mark_price']:.2f}")
                    logger.info(f"Unrealized P&L: {pos['unrealized_pnl']:.2f} USDT")
                    logger.info(f"Liquidation Price: {pos['liquidation_price']:.2f}")
                    logger.info(f"Leverage: {pos['leverage']}x")
                    logger.info(f"Margin Type: {pos['margin_type']}")
                    logger.info("-" * 20)
            else:
                logger.info("📈 OPEN POSITIONS: None")
            logger.info("")

            # Display Orders
            if orders:
                logger.info("📋 OPEN ORDERS")
                logger.info("-" * 40)
                for order in orders:
                    logger.info(f"ID: {order['order_id']}")
                    logger.info(f"Symbol: {order['symbol']}")
                    logger.info(f"Side: {order['side'].upper()}")
                    logger.info(f"Type: {order['type']}")
                    logger.info(f"Amount: {order['amount']:.6f}")
                    logger.info(f"Price: {order['price']:.2f}")
                    logger.info(f"Status: {order['status']}")
                    logger.info("-" * 20)
            else:
                logger.info("📋 OPEN ORDERS: None")
            logger.info("")

            # Display Risk Metrics
            logger.info("⚠️ RISK METRICS")
            logger.info("-" * 40)
            risk = metrics.get("risk_metrics", {})
            logger.info(f"Margin Ratio: {risk.get('margin_ratio_percent', 0):.2f}%")
            logger.info(f"Total Margin Used: {risk.get('total_margin_used', 0):.2f} USDT")
            logger.info(f"Margin Balance: {risk.get('margin_balance', 0):.2f} USDT")
            logger.info("")

            # Display P&L Metrics
            logger.info("📈 P&L METRICS")
            logger.info("-" * 40)
            pnl = metrics.get("pnl_metrics", {})
            logger.info(f"Total P&L: {pnl.get('total_pnl_percentage', 0):.2f}%")
            logger.info(f"Position P&L: {pnl.get('unrealized_pnl_percentage', 0):.2f}%")
            logger.info("")

            logger.info("=" * 80)
            logger.info("✅ Wallet status report completed!")
            logger.info("=" * 80)

        except Exception as e:
            logger.error(f"Failed to display wallet status: {e}")

    def save_report(self, filename: str = "wallet_report.txt") -> None:
        """Save wallet report to file."""
        try:
            # Redirect logging to capture output
            import io
            import sys
            
            # Capture console output
            old_stdout = sys.stdout
            sys.stdout = io.StringIO()
            
            # Generate report
            self.display_wallet_status()
            
            # Get captured output
            report_content = sys.stdout.getvalue()
            sys.stdout = old_stdout
            
            # Save to file
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            logger.info(f"📄 Report saved to: {filename}")
            
        except Exception as e:
            logger.error(f"Failed to save report: {e}")


def main():
    """Main function to run wallet checker."""
    try:
        logger.info("🚀 Starting Wallet Checker...")
        
        # Initialize wallet checker
        checker = WalletChecker()
        
        # Initialize exchange
        if not checker.initialize_exchange():
            logger.error("Failed to initialize exchange")
            return
        
        # Display wallet status
        checker.display_wallet_status()
        
        # Save report
        checker.save_report()
        
        logger.info("✅ Wallet check completed!")
        
    except Exception as e:
        logger.error(f"Wallet check failed: {e}")


if __name__ == "__main__":
    main() 
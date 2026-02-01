"""
All-in-One Binance Futures Testnet Trading Bot
Supports: MARKET & LIMIT orders (BUY / SELL)
"""

import argparse
import logging
import os
import sys
from binance.client import Client

from binance.exceptions import BinanceAPIException, BinanceRequestException

# ================= CONFIG =================
TESTNET_URL = "https://testnet.binancefuture.com"
LOG_FILE = "trading.log"

# ================= LOGGING =================
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ================= CLI =================
def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot"
    )

    parser.add_argument("--symbol", required=True, help="e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"])
    parser.add_argument("--type", required=True, choices=["MARKET", "LIMIT"])
    parser.add_argument("--quantity", required=True, type=float)
    parser.add_argument("--price", type=float, help="Required for LIMIT orders")

    args = parser.parse_args()

    if args.type == "LIMIT" and args.price is None:
        parser.error("LIMIT order requires --price")

    return args

# ================= BINANCE CLIENT =================
def get_client():
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        print("❌ API keys not set")
        print("Set BINANCE_API_KEY and BINANCE_API_SECRET")
        sys.exit(1)

    client = Client(api_key, api_secret)
    client.FUTURES_URL = TESTNET_URL
    return client

# ================= ORDER FUNCTION =================
def place_order(client, symbol, side, order_type, quantity, price=None):
    try:
        logging.info(
            f"Order Request: {symbol} {side} {order_type} qty={quantity} price={price}"
        )

        if order_type == "MARKET":
            order = client.futures_create_order(
                symbol=symbol,
                side=side,
                type="MARKET",
                quantity=quantity
            )

        elif order_type == "LIMIT":
            order = client.futures_create_order(
                symbol=symbol,
                side=side,
                type="LIMIT",
                quantity=quantity,
                price=price,
                timeInForce="GTC"
            )

        else:
            raise ValueError("Unsupported order type")

        logging.info(f"Order Response: {order}")
        return order

    except BinanceAPIException as e:
        logging.error(f"Binance API Error: {e.message}")
        raise
    except BinanceRequestException as e:
        logging.error(f"Request Error: {str(e)}")
        raise
    except Exception as e:
        logging.error(f"Unexpected Error: {str(e)}")
        raise

# ================= MAIN =================
def main():
    args = parse_arguments()
    client = get_client()

    print("\n📤 ORDER REQUEST")
    print("------------------------")
    print(f"Symbol      : {args.symbol}")
    print(f"Side        : {args.side}")
    print(f"Order Type  : {args.type}")
    print(f"Quantity    : {args.quantity}")
    if args.price:
        print(f"Price       : {args.price}")

    try:
        order = place_order(
            client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price
        )

        print("\n✅ ORDER SUCCESS")
        print("------------------------")
        print(f"Order ID        : {order.get('orderId')}")
        print(f"Status          : {order.get('status')}")
        print(f"Executed Qty    : {order.get('executedQty')}")
        print(f"Average Price   : {order.get('avgPrice', 'N/A')}")

    except Exception as e:
        print("\n❌ ORDER FAILED")
        print(str(e))

# ================= RUN =================
if __name__ == "__main__":
    main()

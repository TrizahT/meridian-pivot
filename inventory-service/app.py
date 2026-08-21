from flask import Flask, jsonify
import threading
import time
import requests

app = Flask(__name__)

# In-memory cache of the latest known stock
stock_cache = {}

# Original specification: poll every 5 minutes
POLL_INTERVAL = 300


# -----------------------------
# Simulated Warehouse API
# -----------------------------
@app.route("/warehouse/stock", methods=["GET"])
def warehouse_stock():
    """
    Simulates the warehouse's inventory API.
    """

    stock_data = {
        "SKU123": 15,
        "SKU456": 8,
        "SKU789": 0
    }

    return jsonify(stock_data)


# -----------------------------
# Poll warehouse API
# -----------------------------
def poll_warehouse():
    while True:
        try:
            response = requests.get(
                "http://127.0.0.1:5000/warehouse/stock",
                timeout=5
            )

            response.raise_for_status()

            latest_stock = response.json()

            stock_cache.clear()
            stock_cache.update(latest_stock)

            print("Stock cache updated:", stock_cache)

        except requests.RequestException as error:
            print("Warehouse polling failed:", error)

        time.sleep(POLL_INTERVAL)


# -----------------------------
# Query stock
# -----------------------------
@app.route("/stock/<product_id>", methods=["GET"])
def get_stock(product_id):

    if product_id not in stock_cache:
        return jsonify({
            "error": "Product not found in cache"
        }), 404

    quantity = stock_cache[product_id]

    return jsonify({
        "product_id": product_id,
        "stock": quantity,
        "in_stock": quantity > 0
    })


# -----------------------------
# Start poller
# -----------------------------
def start_poller():
    poller = threading.Thread(
        target=poll_warehouse,
        daemon=True
    )

    poller.start()


if __name__ == "__main__":
    start_poller()

    app.run(
        port=5000,
        debug=True,
        use_reloader=False
    )
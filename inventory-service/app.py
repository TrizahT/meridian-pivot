from flask import Flask, jsonify, request
import hmac
import hashlib

app = Flask(__name__)

SECRET = b"northstar-secret"

# Replaces the old polling-based cache updates
stock_cache = {
    "SKU123": 15,
    "SKU456": 8,
    "SKU789": 0
}


@app.route("/webhook", methods=["POST"])
def inventory_webhook():
    payload = request.get_data()
    received_signature = request.headers.get("X-Signature", "")

    expected_signature = hmac.new(
        SECRET,
        payload,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(
        received_signature,
        expected_signature
    ):
        return jsonify({
            "message": "Invalid signature"
        }), 401

    try:
        data = request.get_json()

        product_id = data["product_id"]
        stock = data["stock"]

        stock_cache[product_id] = stock

        print(
            f"Stock updated: {product_id} = {stock}"
        )

        return jsonify({
            "message": "Stock updated successfully",
            "product_id": product_id,
            "stock": stock
        }), 200

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "message": "Invalid webhook payload"
        }), 400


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


if __name__ == "__main__":
    app.run(
        port=5000,
        debug=True,
        use_reloader=False
    )
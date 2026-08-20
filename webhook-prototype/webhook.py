from flask import Flask, request
import hmac
import hashlib

app = Flask(__name__)

SECRET = b"northstar-secret"


@app.route("/webhook", methods=["POST"])
def webhook():
    payload = request.get_data()
    received_signature = request.headers.get("X-Signature", "")

    expected_signature = hmac.new(
        SECRET,
        payload,
        hashlib.sha256
    ).hexdigest()

    if hmac.compare_digest(received_signature, expected_signature):
        print("VALID WEBHOOK")
        print("Payload:", payload)
        return {"message": "Webhook accepted"}, 200

    print("INVALID WEBHOOK")
    return {"message": "Invalid signature"}, 401


if __name__ == "__main__":
    app.run(port=5000, debug=True)
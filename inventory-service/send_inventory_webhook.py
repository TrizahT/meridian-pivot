import requests
import hmac
import hashlib

SECRET = b"northstar-secret"

payload = b'{"product_id": "SKU123", "stock": 25}'

signature = hmac.new(
    SECRET,
    payload,
    hashlib.sha256
).hexdigest()


response = requests.post(
    "http://127.0.0.1:5000/webhook",
    data=payload,
    headers={
        "X-Signature": signature,
        "Content-Type": "application/json"
    }
)

print("Status:", response.status_code)
print("Response:", response.json())
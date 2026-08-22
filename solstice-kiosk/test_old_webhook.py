import requests
import hmac
import hashlib
import json

SECRET = b"solstice-secret"

payload_data = {
    "job_id": "OLD-JOB-123",
    "attendee_id": "A003",
    "status": "PRINTED"
}

payload = json.dumps(payload_data).encode()

signature = hmac.new(
    SECRET,
    payload,
    hashlib.sha256
).hexdigest()

response = requests.post(
    "http://127.0.0.1:5001/printer-webhook",
    data=payload,
    headers={
        "X-Signature": signature,
        "Content-Type": "application/json"
    }
)

print("Status:", response.status_code)
print("Response:", response.json())
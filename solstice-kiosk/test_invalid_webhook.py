import requests

payload = b'{"job_id": "fake-job", "attendee_id": "A003", "status": "PRINTED"}'

# Deliberately incorrect signature
signature = "this-is-not-a-valid-signature"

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
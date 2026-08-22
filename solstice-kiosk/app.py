from flask import Flask, jsonify, request, render_template
from queue import Queue
from threading import Thread
import uuid
import time
import hmac
import hashlib
import requests

app = Flask(__name__)

# Simulated vendor message queue
print_queue = Queue()

# Shared secret used to verify printer webhook callbacks
WEBHOOK_SECRET = b"solstice-secret"

# Attendee records
attendees = {
    "A001": {"name": "Alice", "status": "NOT_CHECKED_IN", "job_id": None},
    "A002": {"name": "Brian", "status": "NOT_CHECKED_IN", "job_id": None},
    "A003": {"name": "Carol", "status": "NOT_CHECKED_IN", "job_id": None},
}


def printer_worker():
    """Simulates the badge-printer vendor consuming print jobs."""
    while True:
        job = print_queue.get()

        print("Print request received:", job)

        # Simulate asynchronous printer processing
        time.sleep(3)

        # Simulate the printer sending a webhook callback
        payload = (
            '{"job_id": "' + job["job_id"] +
            '", "attendee_id": "' + job["attendee_id"] +
            '", "status": "PRINTED"}'
        ).encode()

        signature = hmac.new(
            WEBHOOK_SECRET,
            payload,
            hashlib.sha256
        ).hexdigest()

        try:
            response = requests.post(
                "http://127.0.0.1:5001/printer-webhook",
                data=payload,
                headers={
                    "X-Signature": signature,
                    "Content-Type": "application/json"
                },
                timeout=5
            )

            print(
                "Webhook response:",
                response.status_code,
                response.json()
            )

        except requests.RequestException as error:
            print("Webhook delivery failed:", error)

        print_queue.task_done()


# Start printer worker
worker = Thread(target=printer_worker, daemon=True)
worker.start()


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/scan/<attendee_id>")
def scan_attendee(attendee_id):

    if attendee_id not in attendees:
        return jsonify({
            "error": "Attendee not found"
        }), 404

    attendee = attendees[attendee_id]

    # Prevent duplicate badge requests
    if attendee["status"] in ["PENDING", "PRINTED"]:
        return jsonify({
            "message": "Attendee already has a badge request",
            "attendee_id": attendee_id,
            "status": attendee["status"]
        }), 409

    # Create exactly one print job
    job_id = str(uuid.uuid4())

    attendee["status"] = "PENDING"
    attendee["job_id"] = job_id

    print_queue.put({
        "job_id": job_id,
        "attendee_id": attendee_id,
        "name": attendee["name"]
    })

    return jsonify({
        "message": "Badge printing pending",
        "attendee_id": attendee_id,
        "status": "PENDING",
        "job_id": job_id
    }), 202


@app.get("/status/<attendee_id>")
def attendee_status(attendee_id):

    if attendee_id not in attendees:
        return jsonify({
            "error": "Attendee not found"
        }), 404

    attendee = attendees[attendee_id]

    return jsonify({
        "attendee_id": attendee_id,
        "name": attendee["name"],
        "status": attendee["status"],
        "job_id": attendee["job_id"]
    })


@app.post("/printer-webhook")
def printer_webhook():

    payload = request.get_data()
    received_signature = request.headers.get("X-Signature", "")

    expected_signature = hmac.new(
        WEBHOOK_SECRET,
        payload,
        hashlib.sha256
    ).hexdigest()

    # Reject unauthenticated callbacks
    if not hmac.compare_digest(
        received_signature,
        expected_signature
    ):
        return jsonify({
            "error": "Invalid webhook signature"
        }), 401

    try:
        data = request.get_json()

        job_id = data["job_id"]
        attendee_id = data["attendee_id"]
        status = data["status"]

        if attendee_id not in attendees:
            return jsonify({
                "error": "Attendee not found"
            }), 404

        attendee = attendees[attendee_id]

        # Ignore callbacks belonging to an old job
        if attendee["job_id"] != job_id:
            return jsonify({
                "message": "Webhook ignored",
                "reason": "Job does not match current attendee request"
            }), 409

        # Ignore duplicate webhook confirmations
        if attendee["status"] == "PRINTED":
            return jsonify({
                "message": "Webhook already processed"
            }), 200

        if status == "PRINTED":
            attendee["status"] = "PRINTED"

        return jsonify({
            "message": "Webhook processed",
            "attendee_id": attendee_id,
            "status": attendee["status"]
        }), 200

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Invalid webhook payload"
        }), 400


if __name__ == "__main__":
    app.run(
        port=5001,
        debug=True,
        use_reloader=False
    )
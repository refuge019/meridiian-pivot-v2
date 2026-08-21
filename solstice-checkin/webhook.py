import requests


def send_print_completion(job_id, attendee_id, qr_code):

    response = requests.post(
        "http://127.0.0.1:8000/webhooks/print-complete",
        json={
            "job_id": job_id,
            "attendee_id": attendee_id,
            "qr_code": qr_code,
            "status": "COMPLETED"
        }
    )

    print("Webhook response:")
    print(response.json())
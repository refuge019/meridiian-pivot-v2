from message_queue import get_next_print_job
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

    print("Webhook status code:")
    print(response.status_code)

    print("Webhook response:")
    print(response.json())


def process_print_job():

    job = get_next_print_job()

    if job is None:
        print("No print jobs in the queue.")
        return

    print("Received print job:")
    print(job)

    print("Sending print request to badge printer...")

    # Simulated printing
    print("Badge printed successfully.")

    # THIS is the important part
    print("Sending print completion webhook...")

    send_print_completion(
        job["job_id"],
        job["attendee_id"],
        job["qr_code"]
    )


if __name__ == "__main__":
    process_print_job()
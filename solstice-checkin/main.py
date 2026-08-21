from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from database import get_connection, create_tables, seed_attendees
from message_queue import publish_print_request

app = FastAPI()


class PrintCompletion(BaseModel):
    job_id: str
    attendee_id: int
    qr_code: str
    status: str


@app.on_event("startup")
def startup():
    create_tables()
    seed_attendees()


@app.get("/")
def home():
    return {
        "system": "Solstice Event Check-in",
        "status": "operational"
    }


@app.post("/check-in/{qr_code}")
def check_in(qr_code: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name, qr_code, status, print_job_id
        FROM attendees
        WHERE qr_code = ?
    """, (qr_code,))

    attendee = cursor.fetchone()

    if attendee is None:
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Attendee not found"
        )

    attendee_id, name, qr_code, status, print_job_id = attendee

    if status == "CHECKED_IN":
        connection.close()

        return {
            "status": "already_checked_in",
            "message": "Badge has already been printed."
        }

    if status == "PENDING":
        connection.close()

        return {
            "status": "pending",
            "message": "Badge printing is already in progress.",
            "job_id": print_job_id
        }

    cursor.execute("""
        UPDATE attendees
        SET status = 'PENDING'
        WHERE id = ?
    """, (attendee_id,))

    connection.commit()
    connection.close()

    job = publish_print_request(
        attendee_id,
        qr_code
    )

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE attendees
        SET print_job_id = ?
        WHERE id = ?
    """, (
        job["job_id"],
        attendee_id
    ))

    connection.commit()
    connection.close()

    return {
        "status": "pending",
        "message": "Badge printing is pending.",
        "job": job
    }


@app.post("/webhooks/print-complete")
def print_complete(data: PrintCompletion):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, status
        FROM attendees
        WHERE id = ?
    """, (data.attendee_id,))

    attendee = cursor.fetchone()

    if attendee is None:
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Attendee not found"
        )

    attendee_id, current_status = attendee

    if current_status == "CHECKED_IN":
        connection.close()

        return {
            "status": "already_checked_in",
            "message": "Attendee was already confirmed."
        }

    if data.status != "COMPLETED":
        connection.close()

        raise HTTPException(
            status_code=400,
            detail="Print job has not completed."
        )

    cursor.execute("""
        UPDATE attendees
        SET status = 'CHECKED_IN',
            print_job_id = ?
        WHERE id = ?
    """, (
        data.job_id,
        attendee_id
    ))

    connection.commit()
    connection.close()

    return {
        "status": "checked_in",
        "message": "Badge printing confirmed.",
        "attendee_id": attendee_id,
        "job_id": data.job_id
    }


@app.get("/attendees/{qr_code}")
def get_attendee_status(qr_code: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name, qr_code, status, print_job_id
        FROM attendees
        WHERE qr_code = ?
    """, (qr_code,))

    attendee = cursor.fetchone()

    connection.close()

    if attendee is None:
        raise HTTPException(
            status_code=404,
            detail="Attendee not found"
        )

    attendee_id, name, qr_code, status, print_job_id = attendee

    return {
        "attendee_id": attendee_id,
        "name": name,
        "qr_code": qr_code,
        "status": status,
        "print_job_id": print_job_id
    }
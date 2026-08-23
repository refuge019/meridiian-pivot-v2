from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from database import (
    get_connection,
    create_tables,
    seed_attendees,
)
from message_queue import publish_print_request

import secrets
import string


# ============================================================
# APPLICATION
# ============================================================

app = FastAPI(
    title="Solstice Event Check-in API",
    description="Asynchronous event check-in and badge printing system",
    version="1.0.0",
)


# ============================================================
# FRONTEND
# ============================================================

app.mount(
    "/kiosk",
    StaticFiles(directory="static", html=True),
    name="kiosk",
)


# ============================================================
# MODELS
# ============================================================

class PrintCompletion(BaseModel):
    job_id: str
    attendee_id: int
    qr_code: str
    status: str


class RegistrationRequest(BaseModel):
    name: str


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
def startup():
    create_tables()
    seed_attendees()


# ============================================================
# QR CODE GENERATOR
# ============================================================

def generate_qr_code():

    characters = string.ascii_uppercase + string.digits

    while True:

        code = "SOL-" + "".join(
            secrets.choice(characters)
            for _ in range(6)
        )

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id
            FROM attendees
            WHERE qr_code = ?
            """,
            (code,),
        )

        existing = cursor.fetchone()

        connection.close()

        if existing is None:
            return code


# ============================================================
# HEALTH / HOME
# ============================================================

@app.get("/")
def home():

    return {
        "system": "Solstice Event Check-in",
        "status": "operational",
    }


# ============================================================
# REGISTRATION
# ============================================================

@app.post("/register")
def register_attendee(data: RegistrationRequest):

    name = data.name.strip()

    # --------------------------------------------------------
    # VALIDATE NAME
    # --------------------------------------------------------

    if not name:

        raise HTTPException(
            status_code=400,
            detail="Name is required.",
        )

    if len(name) < 2:

        raise HTTPException(
            status_code=400,
            detail="Please enter a valid name.",
        )

    # --------------------------------------------------------
    # GENERATE UNIQUE QR CODE
    # --------------------------------------------------------

    qr_code = generate_qr_code()

    # --------------------------------------------------------
    # SAVE ATTENDEE
    # --------------------------------------------------------

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO attendees (
            name,
            qr_code,
            status,
            print_job_id
        )
        VALUES (?, ?, 'REGISTERED', NULL)
        """,
        (
            name,
            qr_code,
        ),
    )

    attendee_id = cursor.lastrowid

    connection.commit()
    connection.close()

    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    return {
        "status": "registered",
        "message": "Registration successful.",
        "attendee": {
            "id": attendee_id,
            "name": name,
            "qr_code": qr_code,
        },
    }


# ============================================================
# CHECK-IN
# ============================================================

@app.post("/check-in/{qr_code}")
def check_in(qr_code: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            qr_code,
            status,
            print_job_id
        FROM attendees
        WHERE qr_code = ?
        """,
        (qr_code,),
    )

    attendee = cursor.fetchone()

    # --------------------------------------------------------
    # ATTENDEE NOT FOUND
    # --------------------------------------------------------

    if attendee is None:

        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Attendee not found",
        )

    attendee_id, name, qr_code, status, print_job_id = attendee

    # --------------------------------------------------------
    # ALREADY CHECKED IN
    # --------------------------------------------------------

    if status == "CHECKED_IN":

        connection.close()

        return {
            "status": "already_checked_in",
            "message": "Badge has already been printed.",
            "attendee": {
                "id": attendee_id,
                "name": name,
                "qr_code": qr_code,
            },
        }

    # --------------------------------------------------------
    # PRINTING ALREADY IN PROGRESS
    # --------------------------------------------------------

    if status == "PENDING":

        connection.close()

        return {
            "status": "pending",
            "message": "Badge printing is already in progress.",
            "job_id": print_job_id,
            "attendee": {
                "id": attendee_id,
                "name": name,
                "qr_code": qr_code,
            },
        }

    # --------------------------------------------------------
    # MARK ATTENDEE AS PENDING
    # --------------------------------------------------------

    cursor.execute(
        """
        UPDATE attendees
        SET status = 'PENDING'
        WHERE id = ?
        """,
        (attendee_id,),
    )

    connection.commit()
    connection.close()

    # --------------------------------------------------------
    # PUBLISH PRINT REQUEST
    # --------------------------------------------------------

    job = publish_print_request(
        attendee_id,
        qr_code,
    )

    # --------------------------------------------------------
    # SAVE JOB ID
    # --------------------------------------------------------

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE attendees
        SET print_job_id = ?
        WHERE id = ?
        """,
        (
            job["job_id"],
            attendee_id,
        ),
    )

    connection.commit()
    connection.close()

    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    return {
        "status": "pending",
        "message": "Badge printing is pending.",
        "job": job,
        "attendee": {
            "id": attendee_id,
            "name": name,
            "qr_code": qr_code,
        },
    }


# ============================================================
# PRINT COMPLETION WEBHOOK
# ============================================================

@app.post("/webhooks/print-complete")
def print_complete(data: PrintCompletion):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            status
        FROM attendees
        WHERE id = ?
        """,
        (data.attendee_id,),
    )

    attendee = cursor.fetchone()

    # --------------------------------------------------------
    # ATTENDEE NOT FOUND
    # --------------------------------------------------------

    if attendee is None:

        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Attendee not found",
        )

    attendee_id, current_status = attendee

    # --------------------------------------------------------
    # ALREADY CONFIRMED
    # --------------------------------------------------------

    if current_status == "CHECKED_IN":

        connection.close()

        return {
            "status": "already_checked_in",
            "message": "Attendee was already confirmed.",
        }

    # --------------------------------------------------------
    # VERIFY PRINT STATUS
    # --------------------------------------------------------

    if data.status != "COMPLETED":

        connection.close()

        raise HTTPException(
            status_code=400,
            detail="Print job has not completed.",
        )

    # --------------------------------------------------------
    # MARK ATTENDEE AS CHECKED IN
    # --------------------------------------------------------

    cursor.execute(
        """
        UPDATE attendees
        SET
            status = 'CHECKED_IN',
            print_job_id = ?
        WHERE id = ?
        """,
        (
            data.job_id,
            attendee_id,
        ),
    )

    connection.commit()
    connection.close()

    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    return {
        "status": "checked_in",
        "message": "Badge printing confirmed.",
        "attendee_id": attendee_id,
        "job_id": data.job_id,
    }


# ============================================================
# ATTENDEE STATUS
# ============================================================

@app.get("/attendees/{qr_code}")
def get_attendee_status(qr_code: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            qr_code,
            status,
            print_job_id
        FROM attendees
        WHERE qr_code = ?
        """,
        (qr_code,),
    )

    attendee = cursor.fetchone()

    connection.close()

    # --------------------------------------------------------
    # ATTENDEE NOT FOUND
    # --------------------------------------------------------

    if attendee is None:

        raise HTTPException(
            status_code=404,
            detail="Attendee not found",
        )

    attendee_id, name, qr_code, status, print_job_id = attendee

    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    return {
        "attendee_id": attendee_id,
        "name": name,
        "qr_code": qr_code,
        "status": status,
        "print_job_id": print_job_id,
    }
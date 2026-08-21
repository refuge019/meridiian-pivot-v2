import sqlite3
import uuid

DATABASE = "solstice.db"


def publish_print_request(attendee_id, qr_code):

    job_id = str(uuid.uuid4())

    connection = sqlite3.connect(
        DATABASE,
        timeout=10
    )

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS print_jobs (
            id TEXT PRIMARY KEY,
            attendee_id INTEGER NOT NULL,
            qr_code TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    cursor.execute("""
        INSERT INTO print_jobs
        (id, attendee_id, qr_code, status)
        VALUES (?, ?, ?, ?)
    """, (
        job_id,
        attendee_id,
        qr_code,
        "QUEUED"
    ))

    connection.commit()
    connection.close()

    return {
        "job_id": job_id,
        "attendee_id": attendee_id,
        "qr_code": qr_code
    }


def get_next_print_job():

    connection = sqlite3.connect(
        DATABASE,
        timeout=10
    )

    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, attendee_id, qr_code
        FROM print_jobs
        WHERE status = 'QUEUED'
        ORDER BY rowid
        LIMIT 1
    """)

    job = cursor.fetchone()

    if job is None:
        connection.close()
        return None

    job_id, attendee_id, qr_code = job

    cursor.execute("""
        UPDATE print_jobs
        SET status = 'PROCESSING'
        WHERE id = ?
    """, (job_id,))

    connection.commit()
    connection.close()

    return {
        "job_id": job_id,
        "attendee_id": attendee_id,
        "qr_code": qr_code
    }
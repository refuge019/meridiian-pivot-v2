# Solstice Event Check-in — Asynchronous MVP

## 1. Project Overview

Solstice Event Check-in is an MVP for **Solstice Events Co.**, a company running a multi-day technology conference.

The system allows event staff to check attendees in using their QR codes and initiate badge printing.

The project originally used a synchronous printing approach, where the application waited for the printer to respond before completing check-in.

Because the badge-printer vendor deprecated the synchronous API, the system was redesigned around an **asynchronous architecture**.

The application now creates a print job, places it on a message queue, and keeps the attendee in a `PENDING` state until the printer confirms completion through a webhook.

---

## 2. Problem

The system needed to:

* Accept an attendee QR code.
* Prevent duplicate badge printing.
* Support multiple attendees.
* Provide a visible pending state while printing is in progress.
* Only mark an attendee as checked in after printing is confirmed.
* Handle printer confirmations independently of the order in which requests were created.

The key architectural requirement was therefore:

> **Do not treat an attendee as checked in until the badge printer has confirmed successful printing.**

---

## 3. Solution

The system uses an asynchronous workflow:

```text
QR Scan
   ↓
POST /check-in/{qr_code}
   ↓
Validate attendee
   ↓
Create Print Job
   ↓
PENDING
   ↓
Message Queue
   ↓
Printer Worker
   ↓
Badge Printed
   ↓
Webhook
   ↓
CHECKED_IN
```

The Kiosk does not wait for the printer to finish.

Instead, it displays the `PENDING` state and periodically checks the attendee's status until the webhook confirms completion.

---

## 4. Attendee States

The system uses three primary states.

### `NOT_CHECKED_IN`

The attendee has not started the check-in process.

### `PENDING`

The attendee has been scanned and a badge-printing job is being processed.

A second scan does not create another print job.

### `CHECKED_IN`

The printer has confirmed that the badge was successfully printed.

Further scans are rejected as duplicate check-ins.

---

## 5. Duplicate Protection

Duplicate badge printing is prevented by checking the attendee's current state before creating a new print job.

If the attendee is `PENDING`:

```json
{
  "status": "pending",
  "message": "Badge printing is already in progress."
}
```

If the attendee is already `CHECKED_IN`:

```json
{
  "status": "already_checked_in",
  "message": "Badge has already been printed."
}
```

This ensures that repeated QR scans cannot create additional badge-printing jobs.

---

## 6. System Architecture

The MVP consists of the following components:

```text
                 ┌─────────────────┐
                 │   Kiosk / User  │
                 └────────┬────────┘
                          │
                          ↓
                 ┌─────────────────┐
                 │     FastAPI     │
                 │     Backend     │
                 └────────┬────────┘
                          │
                          ↓
                 ┌─────────────────┐
                 │   Print Job     │
                 │     Queue       │
                 └────────┬────────┘
                          │
                          ↓
                 ┌─────────────────┐
                 │ Printer Worker  │
                 └────────┬────────┘
                          │
                          ↓
                 ┌─────────────────┐
                 │ Printer/Webhook │
                 └────────┬────────┘
                          │
                          ↓
                    CHECKED_IN
```

### Components

**FastAPI**

Handles the API and attendee check-in workflow.

**SQLite**

Stores attendees, statuses, and print-job information.

**Message Queue**

Represents the asynchronous communication between the application and printer worker.

**Printer Worker**

Simulates the external badge-printing service.

**Webhook**

Receives confirmation that a badge has been printed.

**Kiosk**

Provides the browser-based interface used by event staff.

---

## 7. API Endpoints

### `GET /`

Checks whether the system is operational.

Example:

```json
{
  "system": "Solstice Event Check-in",
  "status": "operational"
}
```

### `POST /check-in/{qr_code}`

Starts the attendee check-in process.

Example:

```text
POST /check-in/QR004
```

The attendee becomes `PENDING` and a print job is created.

Example response:

```json
{
  "status": "pending",
  "message": "Badge printing is pending.",
  "job": {
    "job_id": "example-job-id",
    "attendee_id": 4,
    "qr_code": "QR004"
  }
}
```

### `POST /webhooks/print-complete`

Receives confirmation from the simulated printer.

Example:

```json
{
  "job_id": "example-job-id",
  "attendee_id": 4,
  "qr_code": "QR004",
  "status": "COMPLETED"
}
```

The attendee is then changed to `CHECKED_IN`.

### `GET /attendees/{qr_code}`

Returns the current attendee status.

Example:

```json
{
  "attendee_id": 4,
  "name": "David Mwangi",
  "qr_code": "QR004",
  "status": "CHECKED_IN",
  "print_job_id": "example-job-id"
}
```

---

## 8. Kiosk Interface

The project includes a browser-based check-in Kiosk.

The Kiosk allows staff to:

* Enter or scan an attendee QR code.
* Verify registration.
* Start check-in.
* View attendee information.
* See the `PENDING` printing state.
* Monitor printing progress.
* Receive final check-in confirmation.
* Handle duplicate scans and errors.

The frontend consists of:

```text
static/
├── index.html
├── styles.css
└── app.js
```

The Kiosk communicates with the FastAPI backend and does not communicate directly with the printer.

### Open the Kiosk

Start FastAPI:

```powershell
python -m uvicorn main:app --reload
```

Then open:

```text
http://127.0.0.1:8000/kiosk
```

The API documentation remains available at:

```text
http://127.0.0.1:8000/docs
```

The Kiosk is intended to represent the interface used by event staff, while Swagger is primarily for API testing.

---

## 9. Kiosk Check-in Flow

```text
Staff scans QR code
        ↓
Kiosk sends check-in request
        ↓
Attendee → PENDING
        ↓
Print job created
        ↓
Printer worker processes job
        ↓
Printer confirms completion
        ↓
Webhook received
        ↓
Attendee → CHECKED_IN
        ↓
Kiosk displays confirmation
```

While the attendee is `PENDING`, the Kiosk periodically requests the attendee's status.

Once the backend reports `CHECKED_IN`, polling stops and the Kiosk displays the successful check-in state.

---

## 10. Database

SQLite is used for the MVP.

### Attendee

Stores:

* Attendee ID
* Name
* QR code
* Check-in status
* Print job ID

### Print Job

Stores:

* Job ID
* Attendee ID
* QR code
* Job status

The relationship between the attendee and print job allows the system to track an attendee's badge throughout the asynchronous workflow.

---

## 11. Testing

The system was tested using multiple attendees, including:

```text
Alice Kamau     QR001
Brian Otieno    QR002
Carol Wanjiku   QR003
David Mwangi    QR004
```

Testing covered:

### Successful check-in

```text
NOT_CHECKED_IN
       ↓
PENDING
       ↓
CHECKED_IN
```

### Duplicate scan while pending

A second scan did not create another print job.

### Duplicate scan after printing

A scan after successful printing returned:

```text
already_checked_in
```

and did not create another badge.

### Webhook confirmation

The webhook successfully changed the attendee from:

```text
PENDING → CHECKED_IN
```

### Multiple attendees

Multiple attendees were processed independently, with each print job associated with the correct attendee.

### Job ID persistence

The system was also corrected to persist the generated print-job ID on the attendee record immediately after job creation.

This allows the pending attendee to be associated with the correct print job throughout the workflow.

---

## 12. Technology Stack

```text
Python
FastAPI
Pydantic
SQLite
Pika
Uvicorn
Requests
HTML
CSS
JavaScript
```

The queue and printer worker represent the external infrastructure that would exist in a production environment.

---

## 13. Project Structure

```text
solstice-checkin/

├── main.py
├── database.py
├── message_queue.py
├── printer_worker.py
├── solstice.db
│
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
│
└── README.md
```

---

## 14. How to Run

### 1. Install dependencies

```powershell
pip install fastapi uvicorn pika requests
```

### 2. Start FastAPI

```powershell
python -m uvicorn main:app --reload
```

### 3. Start the printer worker

Open another terminal:

```powershell
python printer_worker.py
```

### 4. Open the Kiosk

```text
http://127.0.0.1:8000/kiosk
```

### 5. Open API documentation

```text
http://127.0.0.1:8000/docs
```

For the complete asynchronous workflow, both FastAPI and the printer worker should be running.

---

## 15. HTTPS and Production Deployment

The current MVP runs locally over HTTP:

```text
http://127.0.0.1:8000/kiosk
```

HTTPS was not required for the local MVP.

For production deployment, the Kiosk should be served through HTTPS with a valid TLS certificate.

A production architecture would look like:

```text
HTTPS
  ↓
Reverse Proxy
  ↓
FastAPI
  ↓
Database / Message Queue
  ↓
Printer Worker
```

Production deployment would additionally require:

* HTTPS/TLS
* Authentication and authorization
* Webhook signature verification
* Production database
* Reliable message broker
* Retry handling
* Dead-letter queue
* Monitoring and logging
* Production printer integration

---

## 16. Current MVP Limitations

This project is a functional MVP and simulation rather than a production event-management platform.

Current limitations include:

* SQLite instead of a production database.
* Simulated message queue.
* Simulated printer worker.
* No production authentication.
* No production webhook signature verification.
* No retry/dead-letter queue.
* Local development deployment.
* No real printer integration.

These components would be strengthened before deployment at a large-scale event.

---

## 17. Final Outcome

The asynchronous architecture successfully addresses the original printer API limitation.

The final workflow is:

```text
SCAN
  ↓
PENDING
  ↓
PRINT JOB
  ↓
MESSAGE QUEUE
  ↓
PRINTER WORKER
  ↓
PRINT COMPLETE
  ↓
WEBHOOK
  ↓
CHECKED_IN
```

The system achieves the key requirements:

* Asynchronous badge printing.
* Visible pending state.
* Confirmation-based check-in.
* Duplicate badge protection.
* Multiple attendee support.
* Print-job tracking.
* Browser-based Kiosk interface.
* API endpoints for testing and integration.

The project demonstrates how the original synchronous check-in architecture was successfully **pivoted to an asynchronous event-driven workflow** while preserving duplicate-scan protection and reliable attendee state management.



# Solstice Event Check-in — Asynchronous MVP

## 1. Project Overview

This project is an MVP for Solstice Events Co., a company running a multi-day technology conference.

The system is designed to check attendees into an event when their QR code is scanned and arrange for their event badge to be printed.

The original system was designed around a synchronous printing process. The application would call the badge printer and wait for the printing response before confirming the attendee as checked in.

During the project, the badge-printer vendor deprecated the synchronous API. This required a pivot to an asynchronous architecture.

The new system does not wait for the printer to immediately respond. Instead, it creates a print job, places the job on a message queue, and keeps the attendee in a `PENDING` state until a webhook confirms that the badge has actually been printed.

---

## 2. The Main Problem

The client required the system to:

* Accept an attendee QR code.
* Prevent an attendee from receiving multiple badges.
* Support at least three attendees.
* Show a pending state while printing is taking place.
* Only mark an attendee as checked in after printing has been confirmed.
* Handle printer confirmations that may arrive in a different order.

The main challenge was therefore changing the system from a synchronous process to an asynchronous process without losing duplicate-scan protection.

---

## 3. What I Built

I built a small FastAPI-based backend with:

* FastAPI
* Python
* SQLite
* Pydantic
* A message queue simulation
* A printer worker
* A webhook endpoint
* Attendee status tracking

The main application is contained in the `solstice-checkin` folder.

---

## 4. How the System Works

The new flow is:

```text
Staff scans attendee QR code
        ↓
POST /check-in/{qr_code}
        ↓
Attendee checked
        ↓
Status becomes PENDING
        ↓
Print job is created
        ↓
Job is placed on the message queue
        ↓
Printer worker receives the job
        ↓
Badge is printed
        ↓
Printer completion is sent to webhook
        ↓
POST /webhooks/print-complete
        ↓
Attendee becomes CHECKED_IN
```

The important change is that the application does not wait for the printer to finish before responding to the kiosk.

---

## 5. Attendee States

The system uses different states to represent the check-in process.

### NOT_CHECKED_IN

The attendee has not started the check-in process.

### PENDING

The attendee has been scanned and a badge-printing job is in progress.

A second scan while the attendee is pending does not create another print job.

### CHECKED_IN

The printer has confirmed that the badge has been successfully printed.

A further scan does not create another badge.

---

## 6. Duplicate Scan Protection

Duplicate scanning was one of the important requirements of the project.

The system checks the attendee status before creating a new print job.

If the attendee is already:

```text
CHECKED_IN
```

the system returns:

```json
{
  "status": "already_checked_in",
  "message": "Badge has already been printed."
}
```

If the attendee is:

```text
PENDING
```

the system returns:

```json
{
  "status": "pending",
  "message": "Badge printing is already in progress."
}
```

This prevents multiple badge-printing requests for the same attendee.

---

## 7. API Endpoints

### GET `/`

Checks whether the system is operational.

Example response:

```json
{
  "system": "Solstice Event Check-in",
  "status": "operational"
}
```

### POST `/check-in/{qr_code}`

Starts the check-in process.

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

### POST `/webhooks/print-complete`

Simulates the badge printer vendor sending a completion notification.

Example request:

```json
{
  "job_id": "example-job-id",
  "attendee_id": 4,
  "qr_code": "QR004",
  "status": "COMPLETED"
}
```

After this confirmation, the attendee becomes `CHECKED_IN`.

### GET `/attendees/{qr_code}`

Used to check the current state of an attendee.

Example:

```text
GET /attendees/QR004
```

Example response:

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

## 8. Printer Worker

The `printer_worker.py` file simulates the badge printer.

The worker receives a print job from the queue.

Example output during testing:

```text
Received print job:
{'job_id': '...', 'attendee_id': 1, 'qr_code': 'QR001'}

Sending print request to badge printer...

Badge printed successfully.
```

The worker represents the external printer service in the MVP.

---

## 9. Database

SQLite is used to store attendee and print-job information.

The attendee record contains information such as:

* attendee ID
* attendee name
* QR code
* check-in status
* print job ID

The print job contains:

* job ID
* attendee ID
* QR code
* job status

This allowed me to track the relationship between an attendee and their print job.

---

## 10. Testing

I tested the system using multiple attendees.

The test attendees included:

```text
Alice Kamau    QR001
Brian Otieno   QR002
Carol Wanjiku  QR003
David Mwangi   QR004
```

The first three attendees were successfully processed and reached:

```text
CHECKED_IN
```

QR004 was also used to test the corrected job-ID persistence behavior.

The system was tested for:

### Successful check-in

An attendee scan created a print job and changed the attendee to:

```text
PENDING
```

After the webhook confirmation:

```text
CHECKED_IN
```

### Duplicate scan while pending

A second scan returned:

```text
Badge printing is already in progress.
```

No second print job was created.

### Duplicate scan after printing

After the webhook confirmation, another scan returned:

```text
Badge has already been printed.
```

No additional badge was printed.

### Webhook confirmation

The webhook successfully changed the attendee from:

```text
PENDING
```

to:

```text
CHECKED_IN
```

### Multiple attendees

The system successfully handled multiple attendees and associated each print job with the correct attendee.

---

## 11. Development Process

I started by building a simple FastAPI application and gradually added functionality.

### Day 1

Initial FastAPI setup and basic endpoints.

### Day 2

Added inventory CRUD functionality and error handling.

### Day 3

Built a small inventory polling MVP to demonstrate understanding of backend development.

### Day 4

Started the Solstice asynchronous event check-in pivot.

Added:

* SQLite attendee storage
* print jobs
* message queue
* printer worker
* pending state
* webhook confirmation

### Day 5

Completed and tested the asynchronous check-in MVP.

Added:

* duplicate-scan protection
* attendee status endpoint
* job ID persistence
* webhook handling
* multiple attendee testing

---

## 12. Problems and Mistakes I Encountered

This project was also a learning process, and I encountered several errors while building it.

### Git conflict

At the beginning, I got stuck in an interactive Git rebase because of a `.gitignore` conflict.

Instead of spending too much time trying to recover the repository, I created a fresh Git repository and started the project again.

This helped me understand the relationship between:

```text
git add
git commit
git push
```

and the GitHub remote repository.

### Invalid JSON

When testing the POST request, I initially sent two JSON objects in one request.

This produced:

```text
422 Unprocessable Content
```

I learned that one HTTP request must contain one valid JSON body.

### Python indentation

I also encountered an `IndentationError` in `database.py`.

This helped me understand that Python's indentation is part of the syntax and not just formatting.

### `queue.py` naming conflict

I created a file called:

```text
queue.py
```

This conflicted with Python's built-in `queue` module.

The error prevented FastAPI from importing correctly.

I renamed the file so that it no longer conflicted with the standard library.

### SQLite database locking

During development, SQLite produced:

```text
sqlite3.OperationalError: database is locked
```

This happened while different processes were interacting with the database.

I learned that database connections and processes need to be managed carefully, especially when running FastAPI and the printer worker at the same time.

### Missing print job ID

One important logic issue was discovered during testing.

An attendee could have:

```text
status = PENDING
```

while:

```text
print_job_id = null
```

even though a print job had already been created.

I corrected the application so that the generated job ID is saved to the attendee record immediately after the print job is created.

This means the system can now track the job while it is still pending.

---

## 13. Technology Stack

```text
Python
FastAPI
Pydantic
SQLite
RabbitMQ-style message queue simulation
Pika
Uvicorn
Requests
```

The printer worker and queue simulate the external badge-printing infrastructure required by the client.

---

## 14. Project Structure

```text
solstice-checkin/
│
├── main.py
├── database.py
├── message_queue.py
├── printer_worker.py
├── solstice.db
└── README.md
```

---

## 15. How to Run

Install the required Python packages:

```bash
pip install fastapi uvicorn pika requests
```

Start the FastAPI application:

```bash
python -m uvicorn main:app --reload
```

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

Run the printer worker in another terminal:

```bash
python printer_worker.py
```

The FastAPI application and printer worker should be running separately during the simulation.

---

## 16. Current MVP Limitations

This is a simulation rather than a production event-management system.

Some limitations include:

* SQLite is being used instead of a production database.
* The message queue is simulated for the MVP.
* The badge printer is simulated by `printer_worker.py`.
* Authentication and authorization have not been implemented.
* There is no production frontend yet.
* The webhook does not currently include production-grade authentication or signature verification.
* There is no retry/dead-letter queue implementation.
* The system has not been deployed to production infrastructure.

These are areas that would need to be addressed before using the system at a real large-scale event.

---

## 17. Final Outcome

The main objective of the pivot was achieved.

The system no longer depends on a synchronous printer response to complete the check-in process.

Instead:

```text
SCAN
 ↓
PENDING
 ↓
PRINT REQUEST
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

The system also prevents duplicate badge printing when an attendee is scanned again while their badge is pending or after their badge has already been printed.

This demonstrates the main architectural change requested by Solstice Events Co. and provides a working MVP of the asynchronous event check-in process.


## 17. Simple Step-by-Step Test

This section shows how to test the complete system from start to finish using one new attendee.

### Step 1 — Start the FastAPI application

Open PowerShell and go to the project folder:

```powershell
cd C:\Users\Admin\Desktop\Meridian-pivot\solstice-checkin
```

Start the application:

```powershell
python -m uvicorn main:app --reload
```

Keep this terminal running.

---

### Step 2 — Start the printer worker

Open a **second PowerShell window**.

Go to the same folder:

```powershell
cd C:\Users\Admin\Desktop\Meridian-pivot\solstice-checkin
```

Run:

```powershell
python printer_worker.py
```

Keep this terminal running as well.

The worker is simulating the external badge printer.

---

### Step 3 — Open FastAPI

Open a browser and go to:

```text
http://127.0.0.1:8000/docs
```

This opens the FastAPI Swagger interface.

The Swagger interface allows the API to be tested without building a separate frontend.

---

### Step 4 — Check that the system is running

Find:

```text
GET /
```

Click:

```text
Try it out → Execute
```

The expected response is:

```json
{
  "system": "Solstice Event Check-in",
  "status": "operational"
}
```

This confirms that the application is running.

---

### Step 5 — Add a new test attendee

Open a **third PowerShell window**.

Go to:

```powershell
cd C:\Users\Admin\Desktop\Meridian-pivot\solstice-checkin
```

Start SQLite through Python:

```powershell
python
```

You will see:

```text
>>>
```

Enter the following commands one at a time:

```python
import sqlite3
```

```python
connection = sqlite3.connect("solstice.db")
```

```python
cursor = connection.cursor()
```

Now add a new attendee:

```python
cursor.execute("""
INSERT INTO attendees (name, qr_code, status, print_job_id)
VALUES (?, ?, ?, ?)
""", ("Test Student", "QR005", "NOT_CHECKED_IN", None))
```

Save the change:

```python
connection.commit()
```

Check that the attendee was added:

```python
cursor.execute("SELECT * FROM attendees WHERE qr_code = 'QR005'")
```

Then:

```python
cursor.fetchall()
```

The result should look similar to:

```text
[(5, 'Test Student', 'QR005', 'NOT_CHECKED_IN', None)]
```

Exit Python:

```python
exit()
```

---

### Step 6 — Scan the attendee

Return to the Swagger browser window.

Find:

```text
POST /check-in/{qr_code}
```

Click:

```text
Try it out
```

For `qr_code`, enter:

```text
QR005
```

Click:

```text
Execute
```

The expected response is:

```json
{
  "status": "pending",
  "message": "Badge printing is pending.",
  "job": {
    "job_id": "YOUR-JOB-ID",
    "attendee_id": 5,
    "qr_code": "QR005"
  }
}
```

Copy the `job_id`.

For example:

```text
YOUR-JOB-ID
```

will be a long ID similar to:

```text
a240639e-a399-4582-bfc3-0eaf102081e6
```

---

### Step 7 — Watch the printer worker

Look at the second PowerShell window where `printer_worker.py` is running.

It should receive the job.

The output will look similar to:

```text
Received print job:
{'job_id': 'YOUR-JOB-ID', 'attendee_id': 5, 'qr_code': 'QR005'}

Sending print request to badge printer...

Badge printed successfully.
```

This represents the external badge printer successfully processing the request.

---

### Step 8 — Confirm printing through the webhook

Return to the Swagger browser.

Find:

```text
POST /webhooks/print-complete
```

Click:

```text
Try it out
```

Enter the following JSON:

```json
{
  "job_id": "YOUR-JOB-ID",
  "attendee_id": 5,
  "qr_code": "QR005",
  "status": "COMPLETED"
}
```

Replace:

```text
YOUR-JOB-ID
```

with the actual job ID from Step 6.

For example:

```json
{
  "job_id": "a240639e-a399-4582-bfc3-0eaf102081e6",
  "attendee_id": 5,
  "qr_code": "QR005",
  "status": "COMPLETED"
}
```

Click:

```text
Execute
```

The expected response is:

```json
{
  "status": "checked_in",
  "message": "Badge printing confirmed.",
  "attendee_id": 5,
  "job_id": "YOUR-JOB-ID"
}
```

This is the point where the system officially considers the attendee checked in.

---

### Step 9 — Verify the attendee

Find:

```text
GET /attendees/{qr_code}
```

Click:

```text
Try it out
```

Enter:

```text
QR005
```

Click:

```text
Execute
```

The expected result is:

```json
{
  "attendee_id": 5,
  "name": "Test Student",
  "qr_code": "QR005",
  "status": "CHECKED_IN",
  "print_job_id": "YOUR-JOB-ID"
}
```

The important change is:

```text
NOT_CHECKED_IN
        ↓
PENDING
        ↓
CHECKED_IN
```

---

### Step 10 — Test the duplicate-scan protection

Now use:

```text
POST /check-in/{qr_code}
```

again with:

```text
QR005
```

Click:

```text
Execute
```

The system should return:

```json
{
  "status": "already_checked_in",
  "message": "Badge has already been printed."
}
```

This proves that the same attendee cannot receive another badge after being checked in.

---

## Complete Test Flow

The entire test can be summarized as:

```text
1. Add attendee
       ↓
2. Scan QR code
       ↓
3. Attendee becomes PENDING
       ↓
4. Print job is created
       ↓
5. Printer worker receives job
       ↓
6. Badge is printed
       ↓
7. Webhook confirms completion
       ↓
8. Attendee becomes CHECKED_IN
       ↓
9. Scan the same QR again
       ↓
10. Second badge is rejected
```

This demonstrates the complete asynchronous check-in workflow required by the Solstice Events Co. pivot.


# Closira Enquiry Management System

A lightweight backend service that simulates Closira's customer enquiry handling workflow.

The system accepts inbound enquiries from multiple channels (WhatsApp, email, call), classifies them into predefined SOP categories, stores enquiry and history data, supports follow-up scheduling and escalation workflows, and exposes REST APIs for tracking enquiry status and history.

Tech Stack:
- Python
- Django
- Django REST Framework
- SQLite
- Thread-based background processing

The enquiry creation endpoint follows an asynchronous workflow.

After persisting the enquiry and generating a unique job ID, the API immediately returns the identifier to the client. SOP classification and response generation continue in a background thread without blocking the request lifecycle.

# Setup Instruction and Dependendies

## Clone Repository

git clone <repo-url>

cd Closira_backend

## Prerequisites

- Python 3.13+
- pip
- Virtual Environment (venv)

## Create Virtual Environment

python -m venv venv

## Activate Virtual Environment

Windows:
venv\Scripts\activate

Linux/Mac:
source venv/bin/activate

## Install Dependencies

pip install -r requirements.txt

## Run Migrations

python manage.py makemigrations

python manage.py migrate

## Start Server

python manage.py runserver

# Reason to Choose Thread-based processing

The assignment requires asynchronous processing after enquiry creation.

Three approaches were considered:

1. Synchronous processing
2. Thread-based processing
3. Celery + Redis

Synchronous processing was rejected because the client would have to wait for SOP classification and response generation before receiving a response.

Celery provides reliability, retries, distributed workers, monitoring and task queues. However it introduces additional infrastructure requirements including Redis, worker processes and deployment complexity.

Since SOP classification consists only of lightweight keyword matching and database updates, a background thread provides a significantly simpler solution while satisfying the asynchronous processing requirement.

For a production-scale system handling large workloads, Celery would be the preferred choice.

# Reason to Choose SQLite

The assignment allows either PostgreSQL or SQLite.

SQLite was selected for the following reasons:

- Zero external dependencies
- Fast local setup
- No database server installation required
- Fully sufficient for the assignment workload
- Simplifies evaluation and reproduction

SQLite stores structured relational data efficiently and supports all functionality required by the project.

PostgreSQL would be preferred in production environments because it provides:

- Better concurrency
- Advanced indexing
- Replication
- Horizontal scalability
- Stronger operational tooling

For a prototype and assessment environment, SQLite provides the fastest path to implementation while maintaining relational consistency.

The enquiry workflow contains highly structured data with well-defined fields:

- enquiry id
- customer name
- email
- message
- status
- SOP classification
- response history

The relationships between enquiries and their history records are naturally relational.

A relational database provides:

- Primary keys
- Referential consistency
- Structured schema validation
- Efficient filtering by enquiry id
- Predictable querying patterns

MongoDB is better suited for highly flexible or evolving document structures where records may contain substantially different fields.

# Schema Description
Since the enquiry domain has a stable schema and strong relationships between entities, a relational database was the more appropriate choice.

## Enquiry Table

Field	                    Purpose
enquiry_job_id	            Unique identifier
enquiry_channel	            Source channel
user_name	                Customer name
user_email	                Customer email
message	                    Original enquiry
matched_sop             	Classified SOP
suggested_response	        Generated response
status	                    Current state
created_at	                Creation timestamp

The Enquiries table acts as the current snapshot of the enquiry.
Frequently accessed data is kept here for efficient lookup.

## Enquiry History Table

Field	                    Purpose
history_id	                Unique history entry
enquiry_job_id	            Parent enquiry
enquiry_channel	            Snapshot data
user_name	                Snapshot data
user_email	                Snapshot data
customer_message	        Original message
event_type	                Created / Follow-up / Escalated
matched_sop	                SOP at event time
response_sent	            Response or reason
status	                    Status at event time
created_at	                Event timestamp

History records are immutable snapshots.

Rather than storing only the latest state, every significant event is preserved, allowing reconstruction of the complete enquiry timeline.

# SOP Clarification Logic

The system classifies enquiries using simple keyword matching.

Supported SOPs:

- Pricing enquiry
- Booking enquiry
- Complaint

Examples:

Pricing:
- price
- pricing
- cost
- fee

Booking:
- booking
- appointment
- schedule
- demo

Complaint:
- complaint
- issue
- refund
- problem

If no keyword matches, the enquiry is automatically escalated.

# API Testing

A Postman collection covering all assignment endpoints is included:

Closira_API_Collection.json

Endpoints covered:
- POST /enquiry
- POST /enquiry/{id}/follow-up
- POST /enquiry/{id}/escalate
- GET /enquiry/{id}/history
- GET /health

# TradeOff and Known Limits

1. Thread-based background processing is not persistent.
   Tasks may be lost if the application process terminates unexpectedly.

2. SOP classification uses static keyword matching.
   It cannot understand context or intent beyond predefined keywords.

3. SQLite supports limited concurrent writes compared to PostgreSQL.

4. History records duplicate some enquiry information intentionally to preserve immutable event snapshots and simplify timeline reconstruction. Making burden to the Database and Server Storage.

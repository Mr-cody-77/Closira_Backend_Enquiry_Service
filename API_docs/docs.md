# API Endpoints Documentation

The assignment specification references FastAPI auto-generated documentation. Since Django REST Framework was used for implementation, equivalent API documentation is provided below with endpoint descriptions, request payloads, response examples, and status codes.

## POST /api/enquiry/

Creates a new enquiry and immediately returns a job ID. SOP classification is processed asynchronously in a background thread.

Request:

```json
{
    "enquiry_channel": "email",
    "user_name": "John Doe",
    "user_email": "john@example.com",
    "message": "What are your pricing plans?"
}
```

Response (201):

```json
{
    "job_id": 1
}
```

---

## POST /api/enquiry/{id}/follow-up/

Schedules a follow-up for an existing enquiry.

Request:

```json
{
    "delay_minutes": 30,
    "message": "Checking if you're still interested."
}
```

Response (201):

```json
{
    "success": true,
    "follow_up_at": "2026-05-24T17:00:00Z",
    "message": "Follow up scheduled"
}
```

---

## POST /api/enquiry/{id}/escalate/

Escalates an enquiry to a human agent and stores the escalation reason.

Request:

```json
{
    "reason": "Customer requested human assistance."
}
```

Response (200):

```json
{
    "success": true,
    "enquiry_job_id": 1,
    "status": "escalated"
}
```

---

## GET /api/enquiry/{id}/history/

Returns the complete status timeline and conversation history of an enquiry.

Response (200):

```json
{
    "success": true,
    "enquiry_job_id": 1,
    "timeline": [
        {
            "event_type": "enquiry_created",
            "status": "processing"
        },
        {
            "event_type": "follow_up_scheduled",
            "status": "follow_up_scheduled"
        }
    ]
}
```

---

## GET /api/health/

Checks API and database connectivity.

Response (200):

```json
{
    "status": "healthy",
    "database": "connected"
}
```

---

## SOP Categories

| Category | Keywords |
|----------|----------|
| Pricing Enquiry | price, pricing, cost, fee |
| Booking Enquiry | booking, appointment, schedule, demo |
| Complaint | complaint, issue, refund, problem |

If no category matches, the enquiry is automatically escalated.

## Common Status Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 201 | Resource Created |
| 400 | Invalid Request |
| 404 | Resource Not Found |
| 500 | Internal Server Error |

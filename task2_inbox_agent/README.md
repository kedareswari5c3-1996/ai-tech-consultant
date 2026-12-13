# Task 2 – Inbox Agent

## Overview

The Inbox Agent is a customer email assistant built using Python and FastAPI. It receives customer email details, connects to the Knowledge Brain API, and prepares a suggested reply using the retrieved support information.

## Features

- Accepts customer email sender, subject, and message.
- Connects to the Knowledge Brain API.
- Retrieves AI-generated answers from the Knowledge Brain.
- Creates a suggested customer email reply.
- Provides a fallback response if the Knowledge Brain is unavailable.
- Requires human review before any reply is sent.
- Does not automatically send emails.

## Technology Stack

- Python
- FastAPI
- Uvicorn
- HTTPX
- Pydantic
- Pytest

## Project Structure

```text
task2_inbox_agent/
├── main.py
├── requirements.txt
├── README.md
└── .venv/
```

## Installation

Open PowerShell in this folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the Application

Make sure the Knowledge Brain API is running on port 8000.

Start the Inbox Agent:

```powershell
python -m uvicorn main:app --reload --port 8001
```

Open the API documentation:

`http://127.0.0.1:8001/docs`

## API Endpoint

### POST /draft

Example request:

```json
{
  "sender": "customer@example.com",
  "subject": "How do I create a newsletter?",
  "body": "Please explain how I can create and send a newsletter."
}
```

The response contains:

- Suggested email subject.
- Generated email draft.
- Knowledge Brain context.
- Human review requirement.

## Human Review and Safety

The Inbox Agent prepares drafts only. It does not send emails automatically. Every generated response has `requires_human_review` set to `true`, ensuring a human can review the content before sending.

## Current Status

The Inbox Agent has been tested successfully with the Knowledge Brain API. It received newsletter instructions and generated a customer email draft.

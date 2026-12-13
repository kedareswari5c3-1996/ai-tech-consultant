# AI Tech Consultant – Capstone Project

## Project Overview

AI Tech Consultant is an AI-powered support automation system designed to help a technology consulting team answer customer questions, prepare email replies, and generate professional project scopes from meeting transcripts.

The project consists of three independent but connected applications.

## Project Tasks

### Task 1: Knowledge Brain – RAG Support Assistant

A Python and FastAPI application that collects support articles from the Brilliant Directories support website and uses Retrieval-Augmented Generation (RAG) to answer customer questions.

**Features:**
- Discovers support articles using the website sitemap and support sections.
- Extracts and stores article content locally in JSON.
- Searches relevant support articles based on customer questions.
- Uses Ollama with the Llama 3.2 model to generate grounded answers.
- Provides source information for answers.
- Returns a human-expert fallback when relevant information is unavailable.
- Supports scheduled daily content synchronization.

**Technologies:** Python, FastAPI, HTTPX, BeautifulSoup, lxml, Ollama, Llama 3.2, pytest.

### Task 2: Inbox Agent – Email Reply Assistant

A Python and FastAPI application that prepares suggested customer email replies using information from the Knowledge Brain.

**Features:**
- Accepts customer sender, subject, and message.
- Connects to the Knowledge Brain API.
- Uses retrieved knowledge to prepare an email reply.
- Provides a fallback response if the Knowledge Brain is unavailable.
- Requires human review before sending.
- Does not automatically send emails.

**Technologies:** Python, FastAPI, HTTPX, Pydantic, Uvicorn.

### Task 3: Meeting-to-Scope-of-Work Generator

A Python and FastAPI application that converts meeting transcripts into structured scopes of work and proposal information.

**Features:**
- Accepts meeting transcript information.
- Generates structured Scope of Work details.
- Rejects transcripts that are too short.
- Supports follow-up comparisons.
- Requires approval before proposal progression.
- Does not automatically send proposal emails.

**Technologies:** Python, FastAPI, Pydantic, pytest.

## Project Structure

```text
ai-tech-consultant/
│
├── task1_knowledge_brain/
│   ├── app/
│   │   ├── main.py
│   │   ├── crawler.py
│   │   ├── search.py
│   │   └── rag.py
│   ├── data/
│   │   └── articles.json
│   ├── tests/
│   ├── daily_sync.py
│   └── requirements.txt
│
├── task2_inbox_agent/
│   ├── main.py
│   ├── requirements.txt
│   └── README.md
│
├── task3_meeting_scope/
│   ├── app/
│   ├── data/
│   ├── tests/
│   └── requirements.txt
│
└── README.md
```

## Setup and Installation

Python 3.14 or a compatible Python version is required.

Each task has its own dependencies and virtual environment.

Install dependencies from the relevant task folder:

```powershell
python -m pip install -r requirements.txt
```

## Running the Applications

### 1. Knowledge Brain

```powershell
cd task1_knowledge_brain
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

### 2. Inbox Agent

Start the Knowledge Brain first. Then open another PowerShell window:

```powershell
cd task2_inbox_agent
.\.venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload --port 8001
```

API documentation:

http://127.0.0.1:8001/docs

### 3. Meeting-to-Scope-of-Work

```powershell
cd task3_meeting_scope
python -m uvicorn app.main:app --reload --port 8002
```

API documentation:

http://127.0.0.1:8002/docs

## Running Automated Tests

### Task 1

```powershell
cd task1_knowledge_brain
.\.venv\Scripts\python.exe -m pytest tests -v
```

### Task 3

```powershell
cd task3_meeting_scope
python -m pytest tests -v
```

## Testing Results

**Task 1 – Knowledge Brain**
- Article search test: Passed.
- Source citation test: Passed.
- Human fallback test: Passed.
- Total: 3 tests passed.

**Task 2 – Inbox Agent**
- Manually tested through the FastAPI Swagger interface.
- Successfully connected to the Knowledge Brain.
- Successfully generated a customer email draft using retrieved support information.
- Human review requirement verified.

**Task 3 – Meeting-to-Scope-of-Work**
- Home endpoint test: Passed.
- Scope generation test: Passed.
- Short transcript validation test: Passed.
- Follow-up comparison test: Passed.
- Proposal approval test: Passed.
- No automatic email sending test: Passed.
- Total: 6 tests passed.

## Human Review and Responsible AI

The applications include safeguards to keep humans involved in important decisions.

- The Knowledge Brain provides a fallback when it cannot find relevant information.
- The Inbox Agent prepares drafts but does not send emails automatically.
- The proposal workflow requires approval and does not automatically send emails.

## Conclusion

This capstone demonstrates how AI, Retrieval-Augmented Generation, API integration, automated workflows, and human approval can be combined to improve technology consulting operations.

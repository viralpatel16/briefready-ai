# BriefReady AI

### From Vague Requests to Clear Project Briefs

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![Ollama](https://img.shields.io/badge/Ollama-Qwen3--4B-black)
![Tests](https://img.shields.io/badge/Tests-47%20Passed-brightgreen)

Developed by **Team ByteDetectives** for the
**CodeOfDuty Hackathon — Round 2: The Build**.

---

## Overview

BriefReady AI is an AI-powered project requirement analysis
assistant that transforms unstructured client requests into
clear, structured and evidence-based project briefs.

It helps freelancers, development teams, project managers
and agencies identify what is confirmed, what is unclear,
and which decisions still need client clarification before
development begins.

## Problem Statement

Clients often provide incomplete, vague or ambiguous
project requests.

This can lead to:

- Misunderstood requirements
- Incorrect project estimates
- Unnecessary development work
- Scope creep
- Communication gaps
- Delayed project delivery

BriefReady AI addresses these challenges by combining
AI-based requirement extraction with deterministic
evidence verification and gap detection.

## Key Features

- AI-powered requirement extraction
- Confirmed, Unclear and Missing classifications
- Original source quotation and evidence highlighting
- Deterministic evidence verification
- Controlled evidence recovery for simple feature lists
- Unsupported requirement rejection
- Duplicate requirement detection
- Vague wording detection
- Context-aware missing decision detection
- Prioritised client clarification questions
- Editable project brief generation
- Interactive deliverables checklist
- Editable client questions
- Clipboard export
- Responsive user interface
- Input validation and error handling

## Product Workflow

1. Paste an original client request.
2. AI extracts structured project requirements.
3. Evidence verification checks source quotations.
4. Gap detection identifies missing project decisions.
5. Requirements are classified and prioritised.
6. A structured project brief is generated.
7. Users review, edit and copy the generated outputs.

## System Architecture

```mermaid
flowchart TD
    A[Client Project Request] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[AI Extraction Service]
    D --> E[Ollama Qwen3 4B]
    E --> F[Structured Requirements]
    F --> G[Evidence Verification Engine]
    G --> H[Gap Detection Engine]
    H --> I[Question Prioritisation]
    I --> J[Brief Generation Service]
    J --> K[Interactive Results Interface]
    K --> L[Human Review and Export]
```

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Styling | Tailwind CSS |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| Data Validation | Pydantic |
| AI Runtime | Ollama |
| Language Model | Qwen3 4B |
| API Communication | REST API |
| Testing | Pytest |
| Version Control | Git and GitHub |

## Project Structure

```text
briefready-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   ├── utils/
│   │   ├── config.py
│   │   └── main.py
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── docs/
├── assets/
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.13
- Node.js 20.20 or a compatible newer version
- npm
- Git
- Ollama

### 1. Prepare the AI Model

```bash
ollama pull qwen3:4b
```

Ensure the Ollama service is running before starting
the backend.

### 2. Backend Setup

Open PowerShell:

```powershell
cd backend

python -m venv venv

.\venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt

Copy-Item .env.example .env
```

Configure the backend `.env` file:

```env
APP_NAME="BriefReady AI"
APP_VERSION=1.0.0
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen3:4b
MODEL_TIMEOUT=120
```

Start the backend server:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

- Backend: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open another terminal from the project root:

```powershell
cd frontend

npm install

npm run dev
```

Frontend application:

http://localhost:5173

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome |
| GET | `/api/health` | Backend health check |
| POST | `/api/analyze` | Analyse client project requests |

### Example API Request

```json
{
  "request_text": "Build a modern website with a contact form. Complete it ASAP."
}
```

### Analysis Output

The API returns:

- Original client request
- Structured requirements
- Requirement summary
- Generated project brief
- Deliverables checklist
- Prioritised client questions
- Evidence verification warnings

## Core Innovations

### 1. Evidence Verification Engine

Checks whether extracted source quotations exist
in the original client request.

Controlled list recovery can repair certain incorrect
quotations when the corresponding feature is explicitly
present in the original text.

### 2. Context-Aware Gap Detection

Identifies unresolved project decisions such as budget,
timeline, responsibilities, acceptance criteria and
applicable project-specific requirements.

### 3. Human-in-the-Loop Brief Generation

Separates confirmed requirements from uncertainties
and allows users to edit the generated brief,
deliverables checklist and client questions before sharing.

## Testing

Run the backend test suite:

```powershell
cd backend

.\venv\Scripts\Activate.ps1

python -m pytest tests -v
```

Latest recorded backend test results:

| Metric | Result |
|---|---|
| Total automated tests | 47 |
| Passed | 47 |
| Failed | 0 |
| Warnings | 1 dependency deprecation warning |
| Execution time | 1.63 seconds |
| Automated test pass rate | 100% |

Recorded on 30 December 2026.

Test coverage includes schema validation, API behaviour,
AI response recovery, evidence verification,
gap detection, question prioritisation and brief generation.

The test pass rate does not represent overall AI accuracy.

## Responsible AI

BriefReady AI follows a human-review approach:

- Source evidence is preserved.
- Unsupported quotations are rejected.
- Unknown decisions are marked as unresolved.
- Generated outputs remain editable.
- Users are advised not to enter confidential information.
- AI-generated briefs are not treated as final client approval.

## Current Limitations

- AI extraction may omit or misclassify requirements.
- Exact quotation verification is not full semantic verification.
- Controlled evidence recovery supports only simple lists.
- Local inference performance depends on available hardware.
- Users must review generated outputs before sharing.
- Editing separate output sections does not automatically
  synchronise every other section.

## Round 3 Development Roadmap

### Advanced Evidence Verification

Improve detection of negation, conditional requirements,
conflicting instructions and unsupported interpretations.

### Risk-Based Question Prioritisation

Rank clarification questions based on project blockers,
dependencies and potential scope risks.

### Brief Readiness Analyzer

Introduce a transparent requirement completeness assessment
and support re-analysis after client clarifications.

## Team ByteDetectives

| Member | Team Position |
|---|---|
| Viralkumar Patel | Team Leader |
| Harsh Patel Patel | Team Member |
| Patel Sarthak Atinkumar | Team Member |
| Rushi Patel | Team Member |

## AI Assistance Disclosure

ChatGPT was used to assist with project planning,
code generation, debugging, testing guidance and
documentation preparation.

The development workflow includes local execution,
implementation review, testing and human decisions.

BriefReady AI uses Qwen3 4B through Ollama
for its local AI-powered requirement analysis.

## Hackathon

- Event: CodeOfDuty Hackathon
- Organiser: We Code Coders
- Team: ByteDetectives
- Project: BriefReady AI
- Round: Round 2 — The Build

---

**Clarity before development.**
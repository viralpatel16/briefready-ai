# BriefReady AI

### From Vague Requests to Clear Project Briefs

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![Groq](https://img.shields.io/badge/Groq-GPT--OSS--20B-orange)
![Ollama](https://img.shields.io/badge/Ollama-Local_AI-black)
![Docker](https://img.shields.io/badge/Docker-Deployment-blue)
![Tests](https://img.shields.io/badge/Tests-57%20Passed-brightgreen)

Developed by **Team ByteDetectives** for the
**CodeOfDuty Hackathon — Round 2: The Build**.

---

## Live Demo

| Resource | Link |
|---|---|
| Live Application | [Launch BriefReady AI](https://briefready-ai-49o8.onrender.com) |
| API Documentation | [Swagger UI](https://briefready-ai-49o8.onrender.com/docs) |
| API Health | [Health Check](https://briefready-ai-49o8.onrender.com/api/health) |
| Source Code | [GitHub Repository](https://github.com/viralpatel16/briefready-ai) |

> The application uses free cloud hosting. The first request
> after inactivity may take approximately one minute.

## Overview

BriefReady AI is an AI-powered project requirement analysis
assistant that transforms unstructured client requests into
clear, structured and evidence-based project briefs.

It helps freelancers, development teams, project managers
and agencies identify confirmed requirements, ambiguous
instructions and missing project decisions before development.

## Problem Statement

Incomplete or vague client requests can lead to:

- Misunderstood requirements
- Incorrect project estimates
- Unnecessary development work
- Scope creep
- Communication gaps
- Delayed delivery

BriefReady AI combines AI-powered requirement extraction
with deterministic verification and human review to help
reduce these risks.

## Key Features

- AI-powered requirement extraction
- Confirmed, Unclear and Missing classifications
- Original source quotations
- Interactive source evidence highlighting
- Deterministic evidence verification
- Controlled evidence recovery
- Unsupported requirement rejection
- Duplicate requirement detection
- Ambiguous wording detection
- Context-aware gap detection
- Prioritised client clarification questions
- Editable project brief
- Interactive deliverables checklist
- Editable client questions
- Clipboard export
- Responsive interface
- Local and cloud AI provider support
- Public demo rate limiting

## Product Workflow

1. Paste an original client request.
2. AI extracts structured project requirements.
3. Evidence verification checks source quotations.
4. Review rules identify unsupported or ambiguous findings.
5. Gap detection identifies missing project decisions.
6. Clarification questions are prioritised.
7. A structured project brief is generated.
8. Users review, edit and copy the generated outputs.

## System Architecture

```mermaid
flowchart TD
    A[Client Request] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[AI Provider Selection]
    D --> E[Groq GPT-OSS 20B - Cloud]
    D --> F[Ollama Qwen3 4B - Local]
    E --> G[Structured Requirements]
    F --> G
    G --> H[Pydantic Validation]
    H --> I[Evidence Verification]
    I --> J[Requirement Review]
    J --> K[Gap Detection]
    K --> L[Question Prioritisation]
    L --> M[Brief Generation]
    M --> N[Interactive Results]
    N --> O[Human Review and Export]
```

## Deployment Architecture

```mermaid
flowchart LR
    A[User Browser] --> B[Render Web Service]
    B --> C[React Production Build]
    C --> D[FastAPI REST API]
    D --> E[Groq Cloud API]
    E --> D
    D --> F[Deterministic Verification]
    F --> C
```

The public application runs as a Docker-based web service
on Render. FastAPI serves the React production build
and REST endpoints from the same public origin.

The Groq API key is configured as a private backend
environment variable.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Styling | Tailwind CSS |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| Data Validation | Pydantic |
| Cloud AI Provider | Groq |
| Cloud Model | GPT-OSS 20B |
| Local AI Provider | Ollama |
| Local Model | Qwen3 4B |
| API Communication | REST API, HTTPX |
| Containerisation | Docker |
| Cloud Hosting | Render |
| Testing | Pytest, ESLint |
| Version Control | Git, GitHub |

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
│   ├── benchmark.py
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.13
- Node.js 20.20 or compatible newer version
- npm
- Git
- Groq API key for cloud mode
- Ollama for local mode

### Clone Repository

```bash
git clone https://github.com/viralpatel16/briefready-ai.git
cd briefready-ai
```

### Backend Setup

```powershell
cd backend

python -m venv venv

.\venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt

Copy-Item .env.example .env
```

### Cloud AI Configuration

Configure `backend/.env`:

```env
APP_NAME="BriefReady AI"
APP_VERSION=1.0.0

AI_PROVIDER=groq
GROQ_API_KEY=YOUR_PRIVATE_API_KEY
GROQ_MODEL=openai/gpt-oss-20b
GROQ_TIMEOUT=45
```

Never commit real API keys.

### Alternative: Local AI Configuration

Install and start Ollama, then download the model:

```bash
ollama pull qwen3:4b
```

Configure `backend/.env`:

```env
AI_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen3:4b
MODEL_TIMEOUT=120
```

### Start Backend

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Backend: http://127.0.0.1:8000

### Start Frontend

Open another terminal from the project root:

```powershell
cd frontend
npm ci
npm run dev
```

Frontend: http://localhost:5173

### Production Frontend Build

```powershell
npm run lint
npm run build
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application or local API welcome |
| GET | `/api/health` | Application health check |
| POST | `/api/analyze` | Analyse client requests |
| GET | `/docs` | Interactive API documentation |

### Example API Request

```json
{
  "request_text": "Build a modern website with a contact form. Complete it ASAP."
}
```

### Analysis Output

- Original client request
- Structured requirements
- Requirement summary
- Original evidence
- Generated project brief
- Deliverables checklist
- Prioritised client questions
- Verification warnings

## Core Innovations

### 1. Evidence-First Requirement Analysis

Preserves original source quotations and checks extracted
evidence against the client request.

Controlled recovery can repair certain quotations from
explicit feature lists.

### 2. Hybrid Intelligence

Combines language model extraction with deterministic
rules for validation, ambiguity detection, requirement
review and missing decision identification.

### 3. Human-in-the-Loop Brief Generation

Users can inspect original evidence and edit the generated
brief, deliverables checklist and clarification questions
before sharing the final specification.

### 4. Dual AI Provider Architecture

Supports local Ollama inference for local development and
Groq cloud inference for faster public access without
depending on the developer's laptop.

## Testing and Evaluation

### Automated Backend Tests

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python -m pytest tests -v
```

| Metric | Result |
|---|---|
| Total automated tests | 57 |
| Passed | 57 |
| Failed | 0 |
| Automated test pass rate | 100% |
| Latest execution time | 0.99 seconds |
| Dependency warnings | 1 non-blocking deprecation warning |

Recorded on 30 December 2026.

The automated test pass rate does not represent overall
AI extraction accuracy.

### Cloud AI Performance Benchmark

| Test Case | Response Time |
|---|---:|
| Website and contact form | 1.53 seconds |
| Power BI dashboard | 1.14 seconds |
| Portfolio with exclusions | 1.48 seconds |
| Vague business request | 1.24 seconds |
| Average | 1.35 seconds |

All four benchmark requests completed in one AI attempt.

The benchmark was performed using the local backend
connected to the Groq cloud API. Public application
latency may vary.

### Same-Request Performance Comparison

| Model | Recorded Response Time |
|---|---:|
| Local Ollama Qwen3 4B | 19.98 seconds |
| Cloud Groq GPT-OSS 20B | 1.82 seconds |

The observed response time reduction was approximately
90.89% for the same sample request.

Results depend on hardware, network conditions,
model behaviour and service availability.

### Public Deployment Smoke Test

- Public homepage loaded successfully.
- Backend health endpoint returned healthy.
- Sample project analysis completed successfully.
- Requirement classifications were displayed.
- Source evidence selection worked.
- Confirmed requirement filtering worked.
- Editable project brief was generated.
- Copy project brief action reported success.
- Deliverables and clarification questions were displayed.
- Cloud data processing notice was visible.

## Round 2 Implementation Updates

Compared with the initial planned approach, the implemented
MVP includes:

- Structured AI response recovery.
- Deterministic evidence verification and recovery.
- Requirement review rules.
- Missing primary deliverable detection.
- Dual-provider AI architecture.
- Groq cloud inference for faster analysis.
- Docker-based public deployment.
- Backend-side API key management.
- Basic public demo usage protection.
- Automated tests and performance benchmarks.

## Responsible AI

- Original source evidence is preserved.
- Unsupported quotations are rejected.
- Ambiguous and missing decisions remain unresolved.
- Generated outputs are editable.
- API credentials are kept on the backend.
- Cloud processing is disclosed to users.
- Users are advised not to enter confidential information.
- AI-generated briefs require human review.
- Generated briefs do not constitute final client approval.

## Current Limitations

- AI extraction may omit or misclassify requirements.
- Exact quotation verification does not guarantee full
  semantic correctness.
- Some duplicate or overlapping findings may remain.
- Controlled evidence recovery supports limited patterns.
- Clarification questions are limited to a prioritised set.
- Separate editable output sections are not fully synchronised.
- Free hosting may introduce cold-start delays.
- Cloud API quotas and availability may affect analysis.
- Public demo rate limits are process-local and reset
  after service restarts.
- Exhaustive production load testing has not been completed.

## Round 3 Development Roadmap

### 1. Advanced Evidence Verification

Improve semantic grounding, contradiction detection,
negation handling and conditional requirement analysis.

### 2. Risk-Based Question Prioritisation

Rank clarification questions using project blockers,
requirement dependencies and potential scope risks.

### 3. Brief Readiness Analyzer

Introduce a transparent readiness assessment and enable
re-analysis after clients provide clarification answers.

## Team ByteDetectives

| Member | Team Position |
|---|---|
| Viralkumar Patel | Team Leader |
| Harsh Patel Patel | Team Member |
| Patel Sarthak Atinkumar | Team Member |
| Rushi Patel | Team Member |

## AI Assistance Disclosure

ChatGPT assisted with project planning, code generation,
debugging, testing guidance, deployment configuration
and documentation preparation.

The development workflow includes implementation review,
local execution, testing, deployment and human decisions.

BriefReady AI uses GPT-OSS 20B through Groq for public
cloud-based analysis and supports Qwen3 4B through Ollama
for local analysis.

## Hackathon

- Event: CodeOfDuty Hackathon
- Organiser: We Code Coders
- Team: ByteDetectives
- Project: BriefReady AI
- Round: Round 2 — The Build

---

**Clarity before development.**
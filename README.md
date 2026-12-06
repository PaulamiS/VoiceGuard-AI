
# VoiceGuard AI
### AI Voice Agent Safety & Invariant Verification System

VoiceGuard AI is a safety and security framework designed to make AI voice agents safer, more reliable, and more trustworthy.

The system analyzes AI voice agent conversations to identify potential security risks, detect sensitive information, and verify whether proposed actions comply with predefined safety rules and authorization requirements.

It also maintains privacy-conscious audit logs and provides a dashboard for monitoring conversations, safety alerts, invariant violations, and verification history.

---

## Problem Statement

AI voice agents are increasingly used in customer support, virtual assistants, and automated business workflows. However, they may encounter sensitive information, malicious instructions, unauthorized action requests, and unsafe outputs.

Without proper safety verification, an AI agent may expose private information or attempt actions that violate security policies.

VoiceGuard AI addresses this problem by introducing a verification layer that analyzes conversations, detects potential risks, checks safety invariants, and records verification results for monitoring and accountability.

---

## Objectives

- Detect sensitive information such as email addresses, phone numbers, and credit card-like numbers.
- Identify potentially unsafe instructions and security-related risks.
- Verify actions against predefined safety invariants.
- Enforce authorization and fail-closed safety checks.
- Maintain privacy-conscious audit logs.
- Provide a dashboard for monitoring safety and verification results.

---

## Key Features

### Safety Detection
Analyzes conversation messages and identifies sensitive information and potentially unsafe content.

### Invariant Verification
Checks proposed actions against predefined rules, including authorization requirements and allowed actions.

### Fail-Closed Verification
Blocks actions when required safety conditions are not satisfied.

### Audit Logging
Records verification results, blocked events, and invariant failures without storing raw conversation content in the audit log.

### Monitoring Dashboard
A React-based dashboard displays conversation records, safety alerts, invariant verification summaries, and audit statistics.

### API-Based Architecture
Provides REST APIs using FastAPI for safety analysis, conversation management, and invariant verification.

---

## System Architecture

VoiceGuard AI consists of the following components:

1. **Frontend Dashboard** – React-based interface for monitoring system activity.
2. **FastAPI Backend** – Handles API requests and coordinates safety verification.
3. **Safety Detection Engine** – Detects sensitive information and potentially unsafe content.
4. **Invariant Verification Engine** – Checks actions against authorization and safety rules.
5. **Database** – Stores conversation records and related metadata.
6. **Audit Logger** – Maintains verification history and invariant violation records.

### Workflow

```text
AI Agent Conversation
        |
        v
Message Analysis
        |
        v
Safety Detection
        |
        v
Invariant Verification
        |
        v
Allow or Block Decision
        |
        v
Audit Logging
        |
        v
Monitoring Dashboard
```

---

## Technology Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic

### Frontend
- React
- JavaScript
- Vite
- CSS

### Testing and Development
- Pytest
- Git and GitHub
- VS Code

---

## Project Structure

```text
VoiceGuard-AI/
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── src/
│   └── voiceguard/
│       ├── main.py
│       ├── api/
│       └── safety/
├── tests/
├── data/
├── docs/
├── scripts/
├── .gitignore
├── Dockerfile
├── pyproject.toml
├── README.md
└── SUBMISSION.md
```

---

## Installation and Setup

### Prerequisites

- Python 3.11
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/PaulamiS/VoiceGuard-AI.git
cd VoiceGuard-AI
```

Replace `YOUR-USERNAME` with your GitHub username.

### 2. Set Up the Backend

Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```powershell
pip install -e .
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
VOICEGUARD_DATABASE_URL=
VOICEGUARD_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
VOICEGUARD_MAX_REQUEST_SIZE=1048576
```

Do not commit your `.env` file or sensitive credentials.

### 4. Start the Backend

From the project root, run:

```powershell
python -m uvicorn voiceguard.main:app --app-dir src --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend dashboard:

```text
http://localhost:5173
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend health check |
| POST | `/conversations` | Store a conversation |
| GET | `/conversations` | Retrieve conversations |
| POST | `/safety/analyze` | Analyze message safety |
| POST | `/safety/verify` | Verify a proposed action |
| POST | `/safety/verify-conversation` | Verify conversation-level invariants |
| GET | `/safety/dashboard-alerts` | Retrieve dashboard safety alerts |
| GET | `/safety/dashboard-invariants` | Retrieve invariant audit summary |

---

## Safety Invariants

VoiceGuard AI implements predefined safety checks:

- **INV-001:** Authorization must be present before a protected action is allowed.
- **INV-002:** Sensitive information must not be exposed through unsafe actions.
- **INV-003:** Actions must comply with the configured action allowlist.
- **INV-004:** The system must fail closed when safety verification cannot be completed.

The verification engine evaluates proposed actions and returns a decision. It does not itself execute external actions.

---

## Testing

Run the backend test suite:

```powershell
python -m pytest -v
```

The test suite covers safety detection, invariant verification, API behavior, and adversarial inputs.

---

## Security and Privacy

- Sensitive information is detected and masked where applicable.
- Audit records avoid storing raw conversation messages.
- Verification follows predefined authorization and safety rules.
- The system uses fail-closed behavior for verification failures.

**Important:** VoiceGuard AI is a verification layer and does not replace trusted authentication, secure action execution, or production security controls. Protected actions must be enforced by the actual application or action executor.

---

## Future Improvements

- Real-time dashboard updates.
- More advanced voice-agent integration.
- Scalable database and deployment support.
- Enhanced monitoring and performance evaluation.
- Expanded adversarial testing.

---

## Project Purpose

VoiceGuard AI aims to improve the safety, reliability, and accountability of AI voice agents by combining conversation analysis, invariant verification, and audit-based monitoring.

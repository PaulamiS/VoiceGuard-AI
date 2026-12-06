
# Problem 4 – VoiceGuard AI: AI Voice Agent Safety & Invariant Verification System

**Candidate Name:** Paulami Sahu  
**Institution & Roll Identifier:** VIT Vellore | 23BAI0020  
**GitHub Repository Link:** [https://github.com/PaulamiS/VoiceGuard-AI.git]  
**Target Commit Hash:** [Update with final commit SHA after pushing]

## 1. Problem Definition

AI voice agents process conversational inputs and may encounter sensitive information, malicious instructions, or unauthorized action requests. Without a verification layer, an agent may expose private data or attempt actions that violate security policies. VoiceGuard AI provides conversation safety analysis and action-invariant verification before protected actions are permitted.

## 2. Solution Approach with Use Case

Use case: A voice agent receives a request to perform a protected action.

1. The application submits conversation data or a proposed action to VoiceGuard.
2. The safety engine analyzes messages for sensitive information and unsafe content.
3. The invariant engine checks authorization, action allowlisting, and safety requirements.
4. The system returns a verification decision; unsafe or unverifiable actions are blocked.
5. Verification results are recorded in a privacy-conscious audit log.
6. The dashboard displays conversations, alerts, and verification summaries.

Trade-off: A deterministic rule-based verification layer was chosen over a model-only safety decision. It is easier to test, explain, and enforce consistently, though it may miss risks requiring deeper semantic understanding.

## 3. User Interface Design

A React dashboard provides backend status, conversation counts, safety alerts, invariant violation summaries, and audit statistics. Data is retrieved through REST APIs. The current dashboard supports manual refresh and presents a snapshot rather than real-time streaming.

## 4. System Architecture & Technical Approach

The system uses a React frontend and a Python FastAPI backend. SQLAlchemy with SQLite stores conversation records. Separate modules implement safety detection, invariant verification, API routing, and audit logging.

Message risk is calculated as a weighted sum of detected findings, capped at 100. Risk levels are assigned using configured thresholds: medium ≥25, high ≥50, and critical ≥75. Invariant verification evaluates authorization, sensitive-data restrictions, action allowlisting, and fail-closed behavior.

SQLite and synchronous API processing were selected for simple local development and reproducibility. The modular architecture separates detection from verification and action execution.

## 5. Invariants, Concurrency & Edge Conditions

- INV-001: Protected actions require authorization.
- INV-002: Sensitive information must not be exposed through unsafe actions.
- INV-003: Actions must satisfy the configured allowlist.
- INV-004: Verification failures must fail closed.

Tests target malformed inputs, duplicate conversation identifiers, sensitive-data patterns, obfuscated unsafe instructions, and concurrent database access. The backend test suite passed 70 tests in the development environment. The verifier returns decisions but does not execute external actions; the trusted application must enforce the result.

## 6. Empirical Benchmarks & Performance Metrics

Environment: Windows, Python 3.11.9, pytest 9.2.0, SQLite, and a file-backed temporary database for tests.

**Functional result:** 70 backend tests passed.

Formal latency percentiles, throughput, precision/recall, and production-scale benchmarks have not yet been measured. No production traffic or external benchmark dataset was assumed.

## 7. Trade-Off Analysis & Scalability Limits

SQLite provides simple setup but can become a write-contention bottleneck at 10× concurrent traffic. Repeated dashboard scans of conversations and audit logs may also increase response time as data grows.

For scale, migrate to PostgreSQL, add indexed and paginated queries, move expensive safety analysis to background workers, and use centralized structured logging. A bounded cache or event-driven dashboard updates can reduce repeated full-history scans.

## 8. AI Assistance Audit Log

ChatGPT (OpenAI GPT-6) was used for development guidance, code drafting and refinement, test planning, debugging, and documentation. The developer reviewed and tested the integrated implementation.

One incorrect assumption during development was that pressing the dashboard Refresh button should change historical audit totals. Diagnosis showed that refresh correctly re-fetches the API snapshot; totals change only when new verification events are recorded. The dashboard behavior and explanation were corrected to distinguish manual refresh from real-time updates.

AI-generated suggestions were treated as drafts and validated against the code and automated tests.

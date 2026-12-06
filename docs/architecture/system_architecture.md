
# VoiceGuard AI
## System Architecture

### 1. Architectural Style

VoiceGuard AI uses a modular backend architecture
with asynchronous processing.

The initial implementation will be deployed using
Docker containers.

### 2. Main Components

#### Ingestion API
- Built using FastAPI.
- Accepts conversation events.
- Validates incoming requests.
- Stores accepted events.
- Submits processing jobs.

#### Database
- PostgreSQL.
- Stores conversations, events, policies,
  findings and audit results.

#### Message Queue
- Redis.
- Holds pending analysis jobs.
- Supports asynchronous processing.

#### Background Worker
- Built using Python and Celery.
- Retrieves analysis jobs.
- Executes detection modules.
- Stores completed audit results.

#### Detection Engine
- PII detection.
- Rule-based policy detection.
- Contextual NLP analysis.
- Invariant verification.

#### Risk Engine
- Combines detection findings.
- Assigns severity.
- Calculates risk scores.
- Generates alerts.

#### Frontend
- Built using React.
- Displays call history.
- Displays risk analytics.
- Shows violations and audit reports.

### 3. Processing Flow

1. External system submits conversation events.
2. API validates the incoming data.
3. Events are persisted in PostgreSQL.
4. Analysis jobs enter Redis.
5. Background workers retrieve jobs.
6. Detection modules analyze conversations.
7. Invariant verification checks strict conditions.
8. Risk engine combines the findings.
9. Results are persisted.
10. Dashboard displays audit results.

### 4. Reliability Considerations

- Unique event identifiers.
- Idempotent processing.
- Database transactions.
- Retry and failure handling.
- Policy version tracking.
- Evidence traceability.

### 5. Scalability Considerations

- Asynchronous processing.
- Independently scalable workers.
- Database indexing.
- Queue-based workload distribution.
- Load and stress testing.

### 6. Deployment

The application will use Docker and Docker Compose
to provide reproducible execution.

The final README will contain one command to build
and execute the complete application.

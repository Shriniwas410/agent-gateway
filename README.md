# Agent Gateway

Standardized gateway for AI agent discovery, custom contracts, and secure auditing with Guardrails.

## Overview

Agent Gateway provides a unified interface layer for multi-agent systems:

- **Discovery**: Registry-based agent lookup with capability negotiation
- **Contracts**: Schema-validated request/response contracts per agent endpoint
- **Guardrails**: Input/output filtering, PII redaction, toxicity checks
- **Auditing**: Structured logging with trace IDs for full request lineage

## Architecture

```
Client → Gateway → [Contract Validator] → Agent Router → Target Agent
                 ↓                      ↓
           Guardrails Engine       Audit Logger (structured JSON)
```

## Quick Start

```bash
pip install -r requirements.txt
python -m agent_gateway.server --port 8080
```

## API

### Register an Agent

```http
POST /registry/agents
Content-Type: application/json

{
  "name": "summarizer",
  "endpoint": "http://internal:9000/summarize",
  "contract": {
    "input_schema": {"type": "object", "properties": {"text": {"type": "string"}}},
    "output_schema": {"type": "object", "properties": {"summary": {"type": "string"}}}
  },
  "guardrails": ["pii_redact", "toxicity_filter"]
}
```

### Invoke an Agent

```http
POST /invoke/{agent_name}
Content-Type: application/json

{"text": "Long document text..."}
```

### Audit Logs

```http
GET /audit?trace_id=abc123&from=2024-01-01
```

## Tech Stack

Python · FastAPI · Pydantic · Redis (registry) · OpenTelemetry · Guardrails AI

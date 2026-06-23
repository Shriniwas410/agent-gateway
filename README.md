# Agent Gateway

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688)
![License](https://img.shields.io/badge/license-MIT-green)
![Stack](https://img.shields.io/badge/stack-Guardrails%20%7C%20OpenTelemetry%20%7C%20Redis-purple)

Standardized infrastructure layer for **multi-agent AI systems** — providing unified discovery, schema-validated contracts, NeMo Guardrails integration, and full request lineage auditing across heterogeneous agent backends.

> Built for production-grade agentic deployments where you need to route to 40+ specialized agents with safety guarantees, capability negotiation, and traceability.

---

## Problem

Production multi-agent systems face three compounding problems:

1. **Discovery chaos** — calling code hardcodes agent endpoints; adding/removing agents requires code changes
2. **No safety layer** — agents receive raw user input; PII leaks, prompt injections, and toxic outputs go unchecked
3. **Zero observability** — no structured trace connecting a user request to every intermediate agent hop

Agent Gateway solves all three with a single infrastructure component that sits between clients and agent backends.

---

## Architecture

```
                        ┌────────────────────────────────────────────────┐
                        │                 Agent Gateway                  │
                        │                                                │
  Client Request ──────►│  Contract Validator                            │
  POST /invoke/{name}   │    ├── JSON schema enforcement (input)         │
                        │    └── capability negotiation                  │
                        │              │                                 │
                        │    Guardrails Engine (NeMo / Guardrails AI)    │
                        │    ├── PII redaction (names, emails, SSNs)     │
                        │    ├── toxicity filter                         │
                        │    └── prompt injection detection              │
                        │              │                                 │
                        │    Agent Router                                │
                        │    ├── Registry lookup (Redis)                 │
                        │    ├── Health check + failover                 │
                        │    └── Load balancing (round-robin / weighted) │
                        │              │                                 │
                        │    Target Agent Backend(s)                     │
                        │              │                                 │
                        │    Contract Validator (output)                 │
                        │    └── schema validation + confidence check    │
                        │              │                                 │
                        │    Audit Logger (OpenTelemetry)                │
                        │    └── trace_id, latency, model, tokens, cost  │
                        └────────────────────────────────────────────────┘
                                       │
                              Structured Response
                              + SLA metadata + trace_id
```

---

## Key Features

| Feature | Detail |
|---|---|
| **Agent Registry** | Redis-backed; agents self-register with capability schema |
| **Contract Validation** | Pydantic + JSON Schema on both input and output |
| **Guardrails** | PII redaction, toxicity filter, injection detection (NeMo Guardrails) |
| **Audit Logging** | Full request lineage via OpenTelemetry — trace_id → all hops |
| **Health Management** | Per-agent health checks, automatic failover, circuit breaker |
| **Multi-backend** | Route to FastAPI agents, LangGraph agents, or raw HTTP endpoints |

---

## Quick Start

```bash
git clone https://github.com/Shriniwas410/agent-gateway
cd agent-gateway
pip install -r requirements.txt

# Start gateway (requires Redis)
python -m agent_gateway.server --port 8080
```

### Register an Agent

```http
POST /registry/agents
Content-Type: application/json

{
  "name": "summarizer",
  "endpoint": "http://internal-service:9000/summarize",
  "contract": {
    "input_schema": {
      "type": "object",
      "properties": {"text": {"type": "string"}},
      "required": ["text"]
    },
    "output_schema": {
      "type": "object",
      "properties": {"summary": {"type": "string"}, "confidence": {"type": "number"}}
    }
  },
  "guardrails": ["pii_redact", "toxicity_filter"],
  "health_check_url": "http://internal-service:9000/health"
}
```

### Invoke an Agent

```http
POST /invoke/summarizer
Content-Type: application/json

{
  "text": "Long document text to summarize..."
}

# Response
{
  "result": {"summary": "...", "confidence": 0.94},
  "trace_id": "7f3a2b1c-...",
  "agent": "summarizer",
  "latency_ms": 1203,
  "guardrails_applied": ["pii_redact"],
  "contract_validated": true
}
```

### Query Agent Registry

```http
GET /registry/agents
→ [
    {"name": "summarizer", "status": "healthy", "calls_24h": 4821},
    {"name": "risk-scorer", "status": "healthy", "calls_24h": 1204},
    {"name": "extractor",   "status": "degraded", "p95_ms": 8200}
  ]
```

### Audit Logs

```http
GET /audit?trace_id=7f3a2b1c&from=2025-01-01
→ {
    "trace_id": "7f3a2b1c-...",
    "hops": [
      {"agent": "gateway",    "latency_ms": 12,   "action": "pii_redact"},
      {"agent": "summarizer", "latency_ms": 1191, "tokens": 847, "cost_usd": 0.00021}
    ]
  }
```

---

## Guardrails Configuration

```python
# agent_gateway/guardrails_config.yaml
rails:
  input:
    flows:
      - check toxicity
      - check prompt injection
      - redact PII
  output:
    flows:
      - check output schema
      - check confidence threshold
```

Guardrails are applied per-agent based on the `guardrails` list in the registration payload. Zero-config for standard filters; extensible for custom rails.

---

## Module Overview

```
agent_gateway/
├── server.py          # FastAPI app — /invoke, /registry, /audit endpoints
├── registry.py        # Redis-backed agent registry with health tracking
├── router.py          # Request routing, load balancing, failover logic
├── contracts.py       # Pydantic contract validation (input + output)
├── guardrails.py      # NeMo Guardrails integration and PII redaction
└── audit.py           # OpenTelemetry span creation and structured logging
```

---

## Production Design Decisions

- **Redis for registry** — TTL-based registration means dead agents auto-expire; no manual deregistration needed
- **Per-hop trace IDs** — a single `trace_id` links client request → guardrails → agent → response; searchable in any OTel backend (Jaeger, Honeycomb, Grafana Tempo)
- **Contract validation on output** — not just input; catches agents that drift from their schema under load
- **Circuit breaker per agent** — three consecutive failures open the circuit; gateway routes to healthy replicas without surfacing the error upstream

---

## Tech Stack

| Layer | Technology |
|---|---|
| API server | FastAPI + Uvicorn |
| Agent registry | Redis (TTL-based) |
| Guardrails | NeMo Guardrails + Guardrails AI |
| Observability | OpenTelemetry + Jaeger |
| Schema validation | Pydantic v2 + JSON Schema |
| Config | python-dotenv |

---

## License

MIT

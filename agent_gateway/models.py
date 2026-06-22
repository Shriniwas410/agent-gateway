from pydantic import BaseModel, HttpUrl
from typing import Any, Optional


class ContractSchema(BaseModel):
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]


class AgentRegistration(BaseModel):
    name: str
    endpoint: str
    contract: ContractSchema
    guardrails: list[str] = []
    metadata: dict[str, Any] = {}


class InvokeRequest(BaseModel):
    payload: dict[str, Any]
    trace_id: Optional[str] = None


class InvokeResponse(BaseModel):
    result: dict[str, Any]
    trace_id: str
    agent: str
    latency_ms: float


class AuditEntry(BaseModel):
    trace_id: str
    agent: str
    timestamp: str
    input_hash: str
    output_hash: str
    guardrails_triggered: list[str]
    latency_ms: float
    status: str

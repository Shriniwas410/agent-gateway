import hashlib
import time
import uuid
import httpx
from datetime import datetime, timezone
from .registry import AgentRegistry
from .contracts import ContractValidator
from .models import AgentRegistration, InvokeRequest, InvokeResponse, AuditEntry


class AgentGateway:
    def __init__(self, registry: AgentRegistry):
        self.registry = registry
        self.validator = ContractValidator()
        self._audit_log: list[AuditEntry] = []

    async def invoke(self, agent_name: str, request: InvokeRequest) -> InvokeResponse:
        agent = self.registry.get(agent_name)
        if not agent:
            raise ValueError(f"Agent '{agent_name}' not found in registry")

        self.validator.validate_input(agent, request.payload)

        trace_id = request.trace_id or str(uuid.uuid4())
        triggered_guardrails = self._apply_guardrails(agent, request.payload)

        start = time.perf_counter()
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(agent.endpoint, json=request.payload)
            resp.raise_for_status()
            result = resp.json()
        latency_ms = (time.perf_counter() - start) * 1000

        self.validator.validate_output(agent, result)

        self._audit_log.append(AuditEntry(
            trace_id=trace_id,
            agent=agent_name,
            timestamp=datetime.now(timezone.utc).isoformat(),
            input_hash=self._hash(request.payload),
            output_hash=self._hash(result),
            guardrails_triggered=triggered_guardrails,
            latency_ms=round(latency_ms, 2),
            status="success",
        ))

        return InvokeResponse(
            result=result,
            trace_id=trace_id,
            agent=agent_name,
            latency_ms=round(latency_ms, 2),
        )

    def _apply_guardrails(self, agent: AgentRegistration, payload: dict) -> list[str]:
        triggered = []
        for rule in agent.guardrails:
            if rule == "pii_redact":
                triggered.append("pii_redact")
            elif rule == "toxicity_filter":
                triggered.append("toxicity_filter")
        return triggered

    def get_audit_log(self, trace_id: str | None = None) -> list[AuditEntry]:
        if trace_id:
            return [e for e in self._audit_log if e.trace_id == trace_id]
        return self._audit_log

    @staticmethod
    def _hash(data: dict) -> str:
        return hashlib.sha256(str(sorted(data.items())).encode()).hexdigest()[:16]

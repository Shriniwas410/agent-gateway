from fastapi import FastAPI, HTTPException
from .gateway import AgentGateway
from .registry import AgentRegistry
from .models import AgentRegistration, InvokeRequest

app = FastAPI(title="Agent Gateway", version="0.1.0")
registry = AgentRegistry()
gateway = AgentGateway(registry)


@app.post("/registry/agents")
def register_agent(agent: AgentRegistration):
    registry.register(agent)
    return {"status": "registered", "name": agent.name}


@app.get("/registry/agents")
def list_agents():
    return registry.list_agents()


@app.delete("/registry/agents/{name}")
def deregister_agent(name: str):
    if not registry.deregister(name):
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"status": "deregistered"}


@app.post("/invoke/{agent_name}")
async def invoke(agent_name: str, request: InvokeRequest):
    try:
        return await gateway.invoke(agent_name, request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/audit")
def get_audit(trace_id: str | None = None):
    return gateway.get_audit_log(trace_id)

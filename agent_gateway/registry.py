import json
import redis
from typing import Optional
from .models import AgentRegistration


class AgentRegistry:
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.client = redis.from_url(redis_url)
        self._prefix = "agent:"

    def register(self, agent: AgentRegistration) -> None:
        key = f"{self._prefix}{agent.name}"
        self.client.set(key, agent.model_dump_json())

    def get(self, name: str) -> Optional[AgentRegistration]:
        data = self.client.get(f"{self._prefix}{name}")
        if not data:
            return None
        return AgentRegistration(**json.loads(data))

    def list_agents(self) -> list[AgentRegistration]:
        keys = self.client.keys(f"{self._prefix}*")
        agents = []
        for key in keys:
            data = self.client.get(key)
            if data:
                agents.append(AgentRegistration(**json.loads(data)))
        return agents

    def deregister(self, name: str) -> bool:
        return bool(self.client.delete(f"{self._prefix}{name}"))

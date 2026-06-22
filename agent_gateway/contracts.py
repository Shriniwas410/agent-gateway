import jsonschema
from .models import AgentRegistration


class ContractValidator:
    def validate_input(self, agent: AgentRegistration, payload: dict) -> None:
        try:
            jsonschema.validate(payload, agent.contract.input_schema)
        except jsonschema.ValidationError as e:
            raise ValueError(f"Input contract violation: {e.message}")

    def validate_output(self, agent: AgentRegistration, payload: dict) -> None:
        try:
            jsonschema.validate(payload, agent.contract.output_schema)
        except jsonschema.ValidationError as e:
            raise ValueError(f"Output contract violation: {e.message}")

from pydantic import BaseModel
from pydantic import Field


class HandoffRequest(BaseModel):
    title: str = Field(min_length=6)
    details: str = Field(min_length=12)
    category: str
    priority: str = Field(pattern="^(critical|high|medium|normal)$")
    owner: str
    tags: list[str] = Field(default_factory=list)
    destination_hint: str | None = None


class HandoffPayload(BaseModel):
    subject: str
    body: str
    labels: list[str]
    fields: dict[str, str]


class HandoffDecision(BaseModel):
    destination: str
    adapter: str
    target: str
    matched_rule_id: str
    rationale: str
    routing_rationale: list[str]
    adapter_behavior: str
    required_fields: list[str]
    missing_fields: list[str]
    warnings: list[str]
    payload: HandoffPayload
    delivery_mode: str = "preview"


class HandoffDispatchResult(HandoffDecision):
    dispatch_id: str
    status: str


class HandoffRule(BaseModel):
    rule_id: str
    when: str
    destination: str
    adapter: str
    target: str
    required_fields: list[str]
    routing_signals: list[str]
    warning_signals: list[str]
    adapter_behavior: str


class HandoffAdapterContract(BaseModel):
    adapter: str
    behavior: str
    delivery_modes: list[str]
    generated_payload: list[str]


class HandoffRulesResponse(BaseModel):
    delivery_modes: list[str]
    adapter_contracts: list[HandoffAdapterContract]
    rules: list[HandoffRule]

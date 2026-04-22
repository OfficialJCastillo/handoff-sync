from datetime import UTC
from datetime import datetime
import uuid

from app.schemas.models import HandoffDecision
from app.schemas.models import HandoffDispatchResult
from app.schemas.models import HandoffAdapterContract
from app.schemas.models import HandoffPayload
from app.schemas.models import HandoffRequest
from app.schemas.models import HandoffRule
from app.schemas.models import HandoffRulesResponse


DELIVERY_MODES = ["preview", "dispatch_simulated"]

ADAPTER_CONTRACTS = {
    "slack_notification": {
        "behavior": "Builds a channel-ready incident notification payload without sending a live webhook.",
        "generated_payload": ["subject", "body", "labels", "fields"],
    },
    "github_issue": {
        "behavior": "Builds an issue-style title, body, labels, and routing fields without calling GitHub.",
        "generated_payload": ["subject", "body", "labels", "fields"],
    },
    "queue_record": {
        "behavior": "Builds a normalized queue item for internal work tracking.",
        "generated_payload": ["subject", "body", "labels", "fields"],
    },
    "ticket_record": {
        "behavior": "Builds a service-desk ticket payload for access or support workflows.",
        "generated_payload": ["subject", "body", "labels", "fields"],
    },
    "email_message": {
        "behavior": "Builds an email-style handoff payload for review queues and shared inboxes.",
        "generated_payload": ["subject", "body", "labels", "fields"],
    },
}

ROUTING_RULES = [
    {
        "rule_id": "hint-github-issue",
        "when": "destination hint is github",
        "destination": "engineering-issue-intake",
        "adapter": "github_issue",
        "target": "engineering/triage",
        "required_fields": ["title", "details", "owner", "category", "priority"],
        "routing_signals": ["destination_hint=github"],
        "warning_signals": ["explicit destination override"],
    },
    {
        "rule_id": "incident-critical-slack",
        "when": "incident category or critical priority",
        "destination": "incident-bridge",
        "adapter": "slack_notification",
        "target": "#incident-response",
        "required_fields": ["title", "details", "owner", "impact summary"],
        "routing_signals": ["category=incident", "priority=critical"],
        "warning_signals": ["async delay", "postmortem mirror may be needed"],
    },
    {
        "rule_id": "bug-report-github",
        "when": "bug report category",
        "destination": "engineering-issue-intake",
        "adapter": "github_issue",
        "target": "engineering/triage",
        "required_fields": ["title", "details", "owner", "reproduction details", "affected system"],
        "routing_signals": ["category=bug_report"],
        "warning_signals": ["weak reproduction details"],
    },
    {
        "rule_id": "customer-escalation-queue",
        "when": "customer escalation category",
        "destination": "customer-ops-queue",
        "adapter": "queue_record",
        "target": "customer-escalations",
        "required_fields": ["title", "details", "owner", "customer identifier", "next update owner"],
        "routing_signals": ["category=customer_escalation"],
        "warning_signals": ["customer communication ownership"],
    },
    {
        "rule_id": "access-request-ticket",
        "when": "access request category",
        "destination": "it-service-desk",
        "adapter": "ticket_record",
        "target": "access-requests",
        "required_fields": ["title", "details", "owner", "system", "role or permission scope", "approval owner"],
        "routing_signals": ["category=access_request"],
        "warning_signals": ["over-provisioning", "missing approval"],
    },
    {
        "rule_id": "vendor-request-email",
        "when": "vendor request category or procurement tag",
        "destination": "procurement-review",
        "adapter": "email_message",
        "target": "procurement@company.test",
        "required_fields": ["title", "details", "owner", "spend range", "data handling scope"],
        "routing_signals": ["category=vendor_request", "tag=procurement"],
        "warning_signals": ["security review", "budget ambiguity"],
    },
    {
        "rule_id": "default-ops-queue",
        "when": "fallback route",
        "destination": "operations-inbox",
        "adapter": "queue_record",
        "target": "operations-inbox",
        "required_fields": ["title", "details", "owner", "desired outcome"],
        "routing_signals": ["fallback"],
        "warning_signals": ["ambiguous owner", "hidden dependency"],
    },
]


class HandoffRouter:
    def rules(self) -> HandoffRulesResponse:
        return HandoffRulesResponse(
            delivery_modes=DELIVERY_MODES,
            adapter_contracts=[
                HandoffAdapterContract(
                    adapter=adapter,
                    behavior=contract["behavior"],
                    delivery_modes=DELIVERY_MODES,
                    generated_payload=contract["generated_payload"],
                )
                for adapter, contract in ADAPTER_CONTRACTS.items()
            ],
            rules=[
                HandoffRule(
                    rule_id=rule["rule_id"],
                    when=rule["when"],
                    destination=rule["destination"],
                    adapter=rule["adapter"],
                    target=rule["target"],
                    required_fields=rule["required_fields"],
                    routing_signals=rule["routing_signals"],
                    warning_signals=rule["warning_signals"],
                    adapter_behavior=ADAPTER_CONTRACTS[rule["adapter"]]["behavior"],
                )
                for rule in ROUTING_RULES
            ],
        )

    def preview(self, request: HandoffRequest) -> HandoffDecision:
        rule = self._select_rule(request)
        destination = rule["destination"]
        adapter = rule["adapter"]
        target = rule["target"]
        return HandoffDecision(
            destination=destination,
            adapter=adapter,
            target=target,
            matched_rule_id=rule["rule_id"],
            rationale=self._rationale(request, rule),
            routing_rationale=self._routing_rationale(request, rule),
            adapter_behavior=ADAPTER_CONTRACTS[adapter]["behavior"],
            required_fields=rule["required_fields"],
            missing_fields=self._missing_fields(request, rule),
            warnings=self._warnings(request, rule),
            payload=self._payload(request, destination, target),
            delivery_mode="preview",
        )

    def route(self, request: HandoffRequest) -> HandoffDispatchResult:
        preview = self.preview(request)
        payload = preview.model_dump()
        payload["delivery_mode"] = "dispatch_simulated"
        return HandoffDispatchResult(
            **payload,
            dispatch_id=f"dispatch-{uuid.uuid4().hex[:10]}",
            status=f"Simulated handoff recorded at {datetime.now(UTC).isoformat()}",
        )

    def _select_rule(self, request: HandoffRequest) -> dict[str, object]:
        category = request.category.lower()
        hint = (request.destination_hint or "").lower()
        tags = {tag.lower() for tag in request.tags}

        if hint == "github":
            return self._rule("hint-github-issue")
        if category == "incident" or request.priority == "critical":
            return self._rule("incident-critical-slack")
        if category == "bug_report":
            return self._rule("bug-report-github")
        if category == "customer_escalation":
            return self._rule("customer-escalation-queue")
        if category == "access_request":
            return self._rule("access-request-ticket")
        if category == "vendor_request" or "procurement" in tags:
            return self._rule("vendor-request-email")
        return self._rule("default-ops-queue")

    def _rule(self, rule_id: str) -> dict[str, object]:
        return next(rule for rule in ROUTING_RULES if rule["rule_id"] == rule_id)

    def _rationale(self, request: HandoffRequest, rule: dict[str, object]) -> str:
        return (
            f"Route this {request.category.replace('_', ' ')} item to {rule['destination']} using the {rule['adapter']} "
            f"adapter so the receiving team gets a normalized handoff."
        )

    def _routing_rationale(self, request: HandoffRequest, rule: dict[str, object]) -> list[str]:
        signals = ", ".join(rule["routing_signals"])
        return [
            f"Matched rule {rule['rule_id']} because of {signals}.",
            f"Selected {rule['adapter']} to generate a payload for {rule['target']}.",
            f"Kept delivery in preview/simulated mode so no external system is called.",
        ]

    def _missing_fields(self, request: HandoffRequest, rule: dict[str, object]) -> list[str]:
        text = self._text(request)
        missing = []
        if self._blank(request.owner):
            missing.append("owner")
        if "impact summary" in rule["required_fields"] and not any(
            token in text for token in ["impact", "blocked", "down", "customer", "affected"]
        ):
            missing.append("impact summary")
        if "reproduction details" in rule["required_fields"] and not any(
            token in text for token in ["repro", "reproduce", "steps", "when", "after"]
        ):
            missing.append("reproduction details")
        if "affected system" in rule["required_fields"] and not any(
            token in text for token in ["system", "service", "app", "api", "portal", "database"]
        ):
            missing.append("affected system")
        if "customer identifier" in rule["required_fields"] and not any(
            token in text for token in ["customer", "account", "tenant", "vip"]
        ):
            missing.append("customer identifier")
        if "system" in rule["required_fields"] and not any(
            token in text for token in ["system", "service", "app", "api", "portal", "database"]
        ):
            missing.append("system")
        if "role or permission scope" in rule["required_fields"] and not any(
            token in text for token in ["admin", "read", "write", "viewer", "editor", "permission", "role"]
        ):
            missing.append("role or permission scope")
        if "approval owner" in rule["required_fields"] and not any(
            token in text for token in ["approve", "approval", "manager", "owner"]
        ):
            missing.append("approval owner")
        if "spend range" in rule["required_fields"] and not any(token in text for token in ["budget", "spend", "cost", "$"]):
            missing.append("spend range")
        if "data handling scope" in rule["required_fields"] and not any(
            token in text for token in ["data", "privacy", "security", "regulated"]
        ):
            missing.append("data handling scope")
        if "desired outcome" in rule["required_fields"] and self._is_vague(text):
            missing.append("desired outcome")
        return self._dedupe(missing)

    def _warnings(self, request: HandoffRequest, rule: dict[str, object]) -> list[str]:
        warnings = []
        destination = rule["destination"]
        text = self._text(request)
        if request.priority in {"critical", "high"}:
            warnings.append("High-priority items should be acknowledged before async handoff delays accumulate.")
        if destination == "incident-bridge":
            warnings.append("Incident handoffs may still require a mirrored issue or postmortem record later.")
        if destination == "procurement-review" and "data" in text:
            warnings.append("External data handling may require a security or privacy review.")
        if "customer" in text:
            warnings.append("Customer-facing items need a clear owner for follow-up communication.")
        if "reproduction details" in self._missing_fields(request, rule):
            warnings.append("Weak reproduction details can slow engineering triage after handoff.")
        if "approval owner" in self._missing_fields(request, rule):
            warnings.append("Missing approval ownership can stall downstream fulfillment.")
        return self._dedupe(warnings)

    def _payload(self, request: HandoffRequest, destination: str, target: str) -> HandoffPayload:
        labels = [request.category, request.priority, destination]
        if request.destination_hint:
            labels.append(f"hint:{request.destination_hint}")
        fields = {
            "owner": request.owner,
            "category": request.category,
            "priority": request.priority,
            "target": target,
        }
        if request.tags:
            fields["tags"] = ", ".join(request.tags)

        return HandoffPayload(
            subject=f"[{request.priority.upper()}] {request.title}",
            body=(
                f"Category: {request.category}\n"
                f"Owner: {request.owner}\n"
                f"Target: {target}\n\n"
                f"{request.details}"
            ),
            labels=labels,
            fields=fields,
        )

    def _text(self, request: HandoffRequest) -> str:
        return f"{request.title} {request.details}".lower()

    def _blank(self, value: str | None) -> bool:
        return value is None or not value.strip()

    def _is_vague(self, text: str) -> bool:
        words = [word.strip(".,!?") for word in text.split() if word.strip(".,!?")]
        return len(words) < 8 or "need help" in text

    def _dedupe(self, items: list[str]) -> list[str]:
        seen = set()
        ordered = []
        for item in items:
            if item not in seen:
                seen.add(item)
                ordered.append(item)
        return ordered

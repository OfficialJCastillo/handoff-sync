from datetime import UTC
from datetime import datetime
import uuid

from app.schemas.models import HandoffDecision
from app.schemas.models import HandoffDispatchResult
from app.schemas.models import HandoffPayload
from app.schemas.models import HandoffRequest
from app.schemas.models import HandoffRule


class HandoffRouter:
    def rules(self) -> list[HandoffRule]:
        return [
            HandoffRule(
                rule_id="incident-critical-slack",
                when="incident category or critical priority",
                destination="incident-bridge",
                adapter="slack_notification",
                target="#incident-response",
            ),
            HandoffRule(
                rule_id="bug-report-github",
                when="bug report category",
                destination="engineering-issue-intake",
                adapter="github_issue",
                target="engineering/triage",
            ),
            HandoffRule(
                rule_id="customer-escalation-queue",
                when="customer escalation category",
                destination="customer-ops-queue",
                adapter="queue_record",
                target="customer-escalations",
            ),
            HandoffRule(
                rule_id="access-request-ticket",
                when="access request category",
                destination="it-service-desk",
                adapter="ticket_record",
                target="access-requests",
            ),
            HandoffRule(
                rule_id="vendor-request-email",
                when="vendor request category",
                destination="procurement-review",
                adapter="email_message",
                target="procurement@company.test",
            ),
            HandoffRule(
                rule_id="default-ops-queue",
                when="fallback route",
                destination="operations-inbox",
                adapter="queue_record",
                target="operations-inbox",
            ),
        ]

    def preview(self, request: HandoffRequest) -> HandoffDecision:
        destination, adapter, target = self._route(request)
        return HandoffDecision(
            destination=destination,
            adapter=adapter,
            target=target,
            rationale=self._rationale(request, destination, adapter),
            warnings=self._warnings(request, destination),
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

    def _route(self, request: HandoffRequest) -> tuple[str, str, str]:
        category = request.category.lower()
        hint = (request.destination_hint or "").lower()
        tags = {tag.lower() for tag in request.tags}

        if hint == "github" or category == "bug_report":
            return ("engineering-issue-intake", "github_issue", "engineering/triage")
        if category == "incident" or request.priority == "critical":
            return ("incident-bridge", "slack_notification", "#incident-response")
        if category == "customer_escalation":
            return ("customer-ops-queue", "queue_record", "customer-escalations")
        if category == "access_request":
            return ("it-service-desk", "ticket_record", "access-requests")
        if category == "vendor_request" or "procurement" in tags:
            return ("procurement-review", "email_message", "procurement@company.test")
        return ("operations-inbox", "queue_record", "operations-inbox")

    def _rationale(self, request: HandoffRequest, destination: str, adapter: str) -> str:
        return (
            f"Route this {request.category.replace('_', ' ')} item to {destination} using the {adapter} "
            f"adapter so the receiving team gets a normalized handoff."
        )

    def _warnings(self, request: HandoffRequest, destination: str) -> list[str]:
        warnings = []
        text = f"{request.title} {request.details}".lower()
        if request.priority in {"critical", "high"}:
            warnings.append("High-priority items should be acknowledged before async handoff delays accumulate.")
        if destination == "incident-bridge":
            warnings.append("Incident handoffs may still require a mirrored issue or postmortem record later.")
        if destination == "procurement-review" and "data" in text:
            warnings.append("External data handling may require a security or privacy review.")
        if "customer" in text:
            warnings.append("Customer-facing items need a clear owner for follow-up communication.")
        return warnings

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

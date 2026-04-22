from app.schemas.models import HandoffRequest
from app.services.router import HandoffRouter


def test_incident_preview_routes_to_incident_bridge() -> None:
    decision = HandoffRouter().preview(
        HandoffRequest(
            title="Customer outage needs engineering escalation",
            details="Billing customers are blocked and support needs an incident bridge immediately.",
            category="incident",
            priority="critical",
            owner="support_lead",
            tags=["customer", "billing"],
        )
    )

    assert decision.destination == "incident-bridge"
    assert decision.adapter == "slack_notification"
    assert decision.target == "#incident-response"
    assert decision.matched_rule_id == "incident-critical-slack"
    assert decision.delivery_mode == "preview"
    assert not decision.missing_fields
    assert any("Matched rule incident-critical-slack" in item for item in decision.routing_rationale)
    assert decision.warnings


def test_rules_expose_adapter_contracts_and_required_fields() -> None:
    rules = HandoffRouter().rules()

    assert "dispatch_simulated" in rules.delivery_modes
    bug_rule = next(rule for rule in rules.rules if rule.rule_id == "bug-report-github")
    assert bug_rule.adapter == "github_issue"
    assert "reproduction details" in bug_rule.required_fields
    assert any(contract.adapter == "slack_notification" for contract in rules.adapter_contracts)


def test_bug_report_preview_routes_to_github_issue() -> None:
    decision = HandoffRouter().preview(
        HandoffRequest(
            title="Regression in billing export",
            details="Need engineering triage for a billing export defect found by support this morning.",
            category="bug_report",
            priority="high",
            owner="support_lead",
            destination_hint="github",
        )
    )

    assert decision.destination == "engineering-issue-intake"
    assert decision.adapter == "github_issue"
    assert decision.matched_rule_id == "hint-github-issue"
    assert "github" in decision.routing_rationale[0]
    assert decision.payload.labels[0] == "bug_report"


def test_bug_report_without_reproduction_details_flags_missing_context() -> None:
    decision = HandoffRouter().preview(
        HandoffRequest(
            title="Broken billing export",
            details="The billing export fails for support users this week.",
            category="bug_report",
            priority="high",
            owner="support_lead",
        )
    )

    assert decision.matched_rule_id == "bug-report-github"
    assert "reproduction details" in decision.missing_fields
    assert any("reproduction details" in warning.lower() for warning in decision.warnings)


def test_route_returns_dispatch_metadata() -> None:
    result = HandoffRouter().route(
        HandoffRequest(
            title="New analytics vendor request",
            details="Procurement and data review are needed for a new analytics vendor this week.",
            category="vendor_request",
            priority="medium",
            owner="ops_manager",
            tags=["procurement", "data"],
        )
    )

    assert result.delivery_mode == "dispatch_simulated"
    assert result.dispatch_id.startswith("dispatch-")
    assert "Simulated handoff recorded" in result.status
    assert "spend range" in result.missing_fields

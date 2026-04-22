from fastapi.testclient import TestClient

from main import app


def test_demo_ui_serves_html() -> None:
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "handoff-sync demo UI" in response.text
    assert "Preview handoff" in response.text
    assert "Routing rules" in response.text
    assert "GET /handoff/rules" in response.text
    assert "Adapter behavior" in response.text


def test_handoff_rules_endpoint_serves_policy() -> None:
    client = TestClient(app)

    response = client.get("/handoff/rules")

    assert response.status_code == 200
    data = response.json()
    assert "preview" in data["delivery_modes"]
    assert any(rule["rule_id"] == "incident-critical-slack" for rule in data["rules"])
    assert any(contract["adapter"] == "github_issue" for contract in data["adapter_contracts"])

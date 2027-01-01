from fastapi.testclient import TestClient

from src.main import app
from src.services.tool_gateway import requires_approval

client = TestClient(app)
AGENT = {"X-API-Key": "agent-key"}
APPROVER = {"X-API-Key": "approver-key"}


def _held_request() -> str:
    response = client.post(
        "/api/v1/agent/execute",
        headers=AGENT,
        json={"query": "what is 6 * 7", "require_approval": True},
    )
    assert response.json()["status"] == "approval_required"
    return response.json()["approval_request_id"]


def test_unknown_tools_need_approval():
    assert not requires_approval("calculator")
    assert requires_approval("send_email")


def test_safe_tool_runs_at_once():
    response = client.post(
        "/api/v1/agent/execute", headers=AGENT, json={"query": "what is 6 * 7"}
    )
    assert response.json()["result"] == 42


def test_approval_runs_the_tool_once():
    url = f"/api/v1/approval/requests/{_held_request()}/approve"
    assert client.post(url, headers=APPROVER).json()["result"]["result"] == 42
    assert client.post(url, headers=APPROVER).status_code == 409


def test_rejected_request_cannot_be_approved():
    base = f"/api/v1/approval/requests/{_held_request()}"
    assert client.post(f"{base}/reject", headers=APPROVER).status_code == 200
    assert client.post(f"{base}/approve", headers=APPROVER).status_code == 409


def test_agent_cannot_approve():
    url = f"/api/v1/approval/requests/{_held_request()}/approve"
    assert client.post(url, headers=AGENT).status_code == 401

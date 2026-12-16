import asyncio
import json

from mcp.shared.memory import create_connected_server_and_client_session
from vmware_policy import serve


def call(server, name, args):
    async def run():
        async with create_connected_server_and_client_session(server.mcp._mcp_server) as client:
            return await client.call_tool(name, args)

    return asyncio.run(run())


def check_failure(result, expected):
    assert result.isError is True
    assert isinstance(result.structuredContent, dict), "missing structured failure view"
    view = result.structuredContent["vmware_error"]
    assert expected in view["error"]
    assert view["hint"] is None or isinstance(view["hint"], str)
    # The normalised view must retain the authored error payload.
    assert any(expected in block.text for block in result.content if hasattr(block, "text"))


def test_actual_log_alert_failure_and_business_success_keep_shared_contract(tmp_path, monkeypatch):
    from vmware_log_insight.mcp_server import server
    from vmware_log_insight.ops import alerts

    monkeypatch.setenv("OPS_HOME", str(tmp_path))

    def unavailable(target=None):
        raise ValueError("contract probe backend unavailable")

    monkeypatch.setattr(server, "_get_connection", unavailable)
    serve.configure(server.mcp, serve.ServeOptions(skill="log_insight"))
    failure = call(server, "list_log_alerts", {})
    check_failure(failure, "contract probe backend unavailable")
    payload = {
        "items": [{"error_count": 3, "text": "Error: quoted data"}],
        "returned": 1,
        "total": 1,
        "limit": 50,
        "truncated": False,
        "hint": None,
    }
    monkeypatch.setattr(server, "_get_connection", lambda target=None: object())
    monkeypatch.setattr(alerts, "list_alerts", lambda *args, **kwargs: payload)
    success = call(server, "list_log_alerts", {})
    assert success.isError is False
    assert "vmware_error" not in (success.structuredContent or {})
    assert any(
        json.loads(block.text) == payload for block in success.content if hasattr(block, "text")
    )

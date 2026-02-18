import json
import pytest

from abbh.core.context.engine import EnhancedApplicationContextEngine
from abbh.core.context.graph_persistence import GraphPersistence


@pytest.mark.asyncio
async def test_build_comprehensive_context_from_snapshot(tmp_path):
    # Arrange: write a snapshot file into a temp reports dir
    cfg = {"output": {"directory": str(tmp_path)}}
    gp = GraphPersistence(cfg)

    snapshot = {
        "features": {
            "ace_trust_public": 0.7,
            "ace_trust_admin": 0.2,
            "ace_trust_internal": 0.1,
        },
        "totals": {
            "endpoints": 3,
            "param_names": 2,
            "endpoint_list": [
                "GET /",
                "GET /api/users",
                "POST /graphql",
            ],
            "param_names_list": ["q", "csrf_token"],
            "content_types": {"text/html": 4, "application/json": 6},
            "error_count": 0,
            "total": 10,
            "trust_counts": {"public": 7, "admin": 2, "internal": 1},
            "edges": [
                {"src": "GET /", "dst": "GET /api/users"},
                {"src": "GET /api/users", "dst": "POST /graphql"},
            ],
        },
    }
    gp.append_snapshot(snapshot)

    # Act
    eng = EnhancedApplicationContextEngine(cfg)

    # Patch LLM inference to avoid network and return deterministic structure
    async def fake_infer():
        return {"workflows": ["login", "checkout"], "risk_cues": ["missing_csrf"]}

    eng.infer_business_logic_patterns = fake_infer  # type: ignore

    ctx = await eng.build_comprehensive_context("http://testphp.vulnweb.com/")

    # Assert
    assert ctx.target == "http://testphp.vulnweb.com/"
    assert sorted(ctx.endpoints) == ["GET /", "GET /api/users", "POST /graphql"]
    # param mapping should map global params to each endpoint (best-effort)
    assert set(ctx.endpoint_params.keys()) == set(ctx.endpoints)
    assert set(ctx.endpoint_params["GET /"]) == {"q", "csrf_token"}
    # edges
    assert ("GET /", "GET /api/users") in ctx.edges
    # trust
    assert ctx.trust == {"public": 0.7, "admin": 0.2, "internal": 0.1}
    # tech stack hints
    assert "json_api" in ctx.tech_stack  # from application/json content-types
    assert "html_app" in ctx.tech_stack  # from text/html content-types
    assert "rest_api" in ctx.tech_stack  # from /api/ endpoint
    assert "graphql" in ctx.tech_stack   # from POST /graphql endpoint
    # bl patterns via patched inference
    assert ctx.bl_patterns.get("workflows") == ["login", "checkout"]


@pytest.mark.asyncio
async def test_navigation_and_auth_context(tmp_path):
    eng = EnhancedApplicationContextEngine({"output": {"directory": str(tmp_path)}})

    interaction = {
        "timestamp": 1234567890,
        "request": {
            "url": "http://testphp.vulnweb.com/login?csrf_token=abc123",
            "method": "POST",
            "headers": {
                "Authorization": "Bearer SECRET",
                "X-Other": "foo",
            },
            "post_data": "username=alice&password=redacted",
        },
        "response": {
            "status": 200,
            "headers": {
                "Set-Cookie": "sessionid=xyz789; Path=/; HttpOnly",
                "Content-Type": "text/html",
            },
            "text": '<html><body><form><input type="hidden" name="csrf" value="formToken" /></form></body></html>',
        },
    }

    eng.maintain_navigation_state(interaction)

    auth_ctx = eng.get_auth_context()

    # authenticated heuristic via Set-Cookie containing session/auth
    assert auth_ctx["authenticated"] is True
    assert auth_ctx["last_url"] == "http://testphp.vulnweb.com/login?csrf_token=abc123"

    # tokens
    tokens = auth_ctx["tokens"]
    assert tokens["cookies"].get("sessionid") == "xyz789"
    assert "Bearer SECRET" in tokens["auth_headers"]
    # CSRF sources: header/query and hidden form input
    assert "abc123" in tokens["csrf"]
    assert "formToken" in tokens["csrf"]

    # form token map captured per-URL
    form_tokens = auth_ctx["form_tokens"]
    assert any("formToken" in v for v in form_tokens.values())

    # workflow tracking and trimming logic
    # Add many more steps to trigger trimming to last 50
    for i in range(60):
        eng.maintain_navigation_state({
            "request": {"url": f"http://testphp.vulnweb.com/step{i}", "method": "GET"},
            "response": {"status": 200, "headers": {}},
        })
    auth_ctx2 = eng.get_auth_context()
    assert len(auth_ctx2["workflows"]) <= 50

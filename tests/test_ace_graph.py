from __future__ import annotations
from typing import Any, Dict
import pytest

from abbh.core.context.application_context import ApplicationContextEngine


@pytest.mark.asyncio
async def test_ace_features_accumulate(tmp_path):
    cfg: Dict[str, Any] = {"output": {"directory": str(tmp_path)}}
    ace = ApplicationContextEngine(cfg)

    # Feed a mix of interactions
    req1 = {"method": "GET", "url": "http://t.local/", "headers": {}, "post_data": None}
    resp1 = {"status": 200, "headers": {"content-type": "text/html"}, "content_type": "text/html", "body_preview": "<html>..."}
    ace.update_from_response(req1, resp1, signals={"body_length": 1024})

    req2 = {"method": "GET", "url": "http://t.local/api/users?limit=10", "headers": {}, "post_data": None}
    resp2 = {"status": 200, "headers": {"content-type": "application/json"}, "content_type": "application/json", "body_preview": "{}"}
    ace.update_from_response(req2, resp2, signals={"body_length": 256})

    req3 = {"method": "POST", "url": "http://t.local/login", "headers": {}, "post_data": "username=alice&password=secret"}
    resp3 = {"status": 500, "headers": {"content-type": "text/html"}, "content_type": "text/html", "body_preview": "oops"}
    ace.update_from_response(req3, resp3, signals={"body_length": 512})

    feats = ace.get_latest_features()
    assert feats.get("ace_endpoint_richness", 0) >= 3
    assert feats.get("ace_param_total", 0) >= 3  # user params + query param
    assert feats.get("ace_json_ratio", 0) > 0
    assert feats.get("ace_error_rate", 0) > 0

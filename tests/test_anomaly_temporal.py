from __future__ import annotations
from typing import Any, Dict, List

from abbh.analyzers.anomaly.temporal import TemporalAnalyzer


def _mk_req(url: str) -> Dict[str, Any]:
    return {"method": "GET", "url": url, "headers": {}, "post_data": None}


def _mk_resp(status: int, content_type: str = "text/html") -> Dict[str, Any]:
    return {"status": status, "headers": {"content-type": content_type}, "content_type": content_type, "body_preview": ""}


def test_temporal_anomalies_detect_spike_flip_outlier():
    ta = TemporalAnalyzer({})

    # Server error spike on /a
    for _ in range(6):
        ta.process(_mk_req("http://t.local/a"), _mk_resp(200), {"body_length": 1000})
    anomalies = ta.process(_mk_req("http://t.local/a"), _mk_resp(500), {"body_length": 1000})
    cats = [a.get("category") for a in anomalies]
    assert any(c == "anomaly.temporal.server_error_spike" for c in cats)

    # Content-type flip on /b
    ta.process(_mk_req("http://t.local/b"), _mk_resp(200, "text/html"), {"body_length": 1000})
    anomalies = ta.process(_mk_req("http://t.local/b"), _mk_resp(200, "application/json"), {"body_length": 900})
    cats = [a.get("category") for a in anomalies]
    assert any(c == "anomaly.temporal.content_type_flip" for c in cats)

    # Body length outlier on /c (need at least 5 history points)
    for _ in range(6):
        ta.process(_mk_req("http://t.local/c"), _mk_resp(200), {"body_length": 2000})
    anomalies = ta.process(_mk_req("http://t.local/c"), _mk_resp(200), {"body_length": 100000})
    cats = [a.get("category") for a in anomalies]
    assert any(c == "anomaly.temporal.body_length_outlier" for c in cats)

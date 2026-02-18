import json
from pathlib import Path
from typing import Any, Dict

from abbh.analyzers.cognitive_threat_analyzer import CognitiveThreatAnalyzer


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def test_cta_offline_heuristics_and_deterministic_mode(tmp_path: Path) -> None:
    out_dir = tmp_path / "output"
    cfg: Dict[str, Any] = {
        "output": {"directory": str(out_dir)},
        "analyzers": {"cta": {"deterministic_mode": True, "rag": {"enable_labeling": False}}},
    }

    # Seed an interaction with an SQL error string
    interactions_path = out_dir / "interactions.jsonl"
    _write_jsonl(
        interactions_path,
        [
            {
                "type": "interaction",
                "request": {"method": "GET", "url": "http://testphp.vulnweb.com/?id=1"},
                "response": {
                    "status": 500,
                    "headers": {"content-type": "text/html"},
                    "content_type": "text/html",
                    "body_preview": "You have an error in your SQL syntax near '...SQLSTATE...'",
                },
            }
        ],
    )

    cta = CognitiveThreatAnalyzer(cfg)
    scores = cta.tool_hints()
    assert isinstance(scores, dict)
    # Expect SQLi boosted by regex heuristics and deterministic bias combined
    assert scores.get("sqli", 0.0) > 0.0
    # Deterministic mode yields non-zero scores for fixed tools
    assert any(scores.get(k, 0.0) > 0.0 for k in ("xss", "ssrf", "open_redirect"))

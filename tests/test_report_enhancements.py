from pathlib import Path
import json
from typing import Any, Dict

from abbh.reporting.report_generator import generate_detailed_html_report


def _write_jsonl(path: Path, objs: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for o in objs:
            f.write(json.dumps(o) + "\n")


def test_generate_detailed_html_includes_mermaid_and_poc(tmp_path: Path) -> None:
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    interactions_path = out_dir / "interactions.jsonl"
    findings_path = out_dir / "findings.jsonl"

    # Minimal interaction to avoid empty reads
    _write_jsonl(interactions_path, [
        {
            "type": "interaction",
            "request": {"method": "GET", "url": "http://testphp.vulnweb.com/"},
            "response": {"status": 200, "content_type": "text/html", "body_preview": "<html></html>"},
        }
    ])

    # Create a PoC markdown file and a poc.generated finding
    poc_md = out_dir / "artifacts" / "poc.md"
    poc_md.parent.mkdir(parents=True, exist_ok=True)
    poc_md.write_text("# PoC\n\nStep 1: ...", encoding="utf-8")

    findings = [
        {
            "type": "finding",
            "url": "http://testphp.vulnweb.com/",
            "category": "poc.generated",
            "title": "Generated Proof-of-Concept",
            "details": {"markdown_path": str(poc_md)},
            "severity": "info",
            "confidence": 60,
        },
        {
            "type": "finding",
            "url": "http://testphp.vulnweb.com/",
            "category": "client.xss.reflected",
            "title": "Reflected XSS",
            "details": {"param": "q"},
            "severity": "medium",
            "confidence": 70,
        },
    ]
    _write_jsonl(findings_path, findings)

    # Generate report
    path = generate_detailed_html_report(out_dir, config={"output": {"directory": str(out_dir)}})
    assert path.exists()
    txt = path.read_text(encoding="utf-8")
    assert "Application Graph" in txt
    assert "Generated PoC" in txt

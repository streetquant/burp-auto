import asyncio
import json
from pathlib import Path
from typing import Any, Dict

from abbh.poc.poc_generator import generate_chain_poc
from abbh.core.storage.evidence_store import EvidenceStore


def _write_jsonl(path: Path, objs: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for o in objs:
            f.write(json.dumps(o) + "\n")


def test_generate_chain_poc_markdown_and_finding(tmp_path: Path) -> None:
    out_dir = tmp_path / "output"
    cfg: Dict[str, Any] = {
        "output": {"directory": str(out_dir)},
        "target": {"primary_url": "http://testphp.vulnweb.com/"},
    }
    out_dir.mkdir(parents=True, exist_ok=True)

    # Seed a couple of chain.exec.step entries
    findings_path = out_dir / "findings.jsonl"
    _write_jsonl(findings_path, [
        {"type": "finding", "url": "http://testphp.vulnweb.com/", "category": "chain.exec.step", "title": "Executed action: xss", "details": {"tool": "xss", "args": {"url": "http://testphp.vulnweb.com/"}, "ref": {}}},
        {"type": "finding", "url": "http://testphp.vulnweb.com/", "category": "chain.exec.step", "title": "Executed action: sqli", "details": {"tool": "sqli", "args": {"url": "http://testphp.vulnweb.com/"}, "ref": {}}},
    ])

    evidence = EvidenceStore(cfg, None)

    async def _run() -> Dict[str, Any]:
        return await generate_chain_poc(cfg, evidence, steps=None, capture=False)

    res = asyncio.run(_run())
    assert isinstance(res, dict)
    assert res.get("markdown", "") != ""
    # poc.generated finding should be appended
    lines = findings_path.read_text(encoding="utf-8").strip().splitlines()
    cats = [json.loads(l).get("category") for l in lines if l.strip()]
    assert "poc.generated" in cats

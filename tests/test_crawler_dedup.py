import asyncio
from pathlib import Path
from typing import Any, Dict, Tuple

from abbh.core.browser.crawler import IntelligentCrawler


class _StubAnalyzer:
    async def analyze_raw(self, req: Dict[str, Any], resp: Dict[str, Any]) -> None:
        return None


class _StubExt:
    def __init__(self) -> None:
        self.calls = 0

    async def fetch(self, url: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        self.calls += 1
        # Same path '/a' with query param link; return identical body for both calls
        # so that perceptual dedup (md5 match) triggers on the second visit.
        body = "<html><body><a href='/a?x=1'>next</a></body></html>"
        req_info = {"url": url, "method": "GET", "headers": {}}
        resp_info = {"status": 200, "content_type": "text/html", "body_preview": body, "headers": {}}
        return req_info, resp_info


def test_crawler_perceptual_dedup(tmp_path: Path) -> None:
    out_dir = tmp_path / "output"
    cfg: Dict[str, Any] = {"output": {"directory": str(out_dir)}, "target": {"scope": {"included_domains": ["example.local"]}}}
    out_dir.mkdir(parents=True, exist_ok=True)

    crawler = IntelligentCrawler(cfg)

    # Replace scope check to allow our example URL without DNS
    crawler.scope.included = ["example.local"]

    ext = _StubExt()
    an = _StubAnalyzer()

    async def _run() -> None:
        await crawler.crawl_external(ext, start_url="http://example.local/a", max_pages=3, analyzer=an)

    asyncio.run(_run())

    # Check anomalies.jsonl contains duplicate_page anomaly
    anomalies = (out_dir / "anomalies.jsonl")
    assert anomalies.exists()
    cats = []
    for line in anomalies.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            import json
            obj = json.loads(line)
            cats.append(obj.get("category"))
        except Exception:
            continue
    assert any(c == "anomaly.temporal.duplicate_page" for c in cats)

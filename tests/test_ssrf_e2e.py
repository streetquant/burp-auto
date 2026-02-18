from __future__ import annotations
import asyncio
import json
import os
import socket
import time
import threading
from pathlib import Path
from typing import Any, Dict

import requests
import aiohttp
from fastapi import FastAPI
import uvicorn

from abbh.agents.specialized.ssrf_testing import BasicSSRFTester
from abbh.core.storage.evidence_store import EvidenceStore


class _Server:
    def __init__(self, app: FastAPI) -> None:
        self.app = app
        self.thread: threading.Thread | None = None
        self.server: uvicorn.Server | None = None
        self.host = "127.0.0.1"
        self.port = self._find_port()

    def _find_port(self) -> int:
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        _, port = s.getsockname()
        s.close()
        return int(port)

    def start(self) -> None:
        config = uvicorn.Config(self.app, host=self.host, port=self.port, log_level="warning")
        self.server = uvicorn.Server(config)
        def _run():
            asyncio.run(self.server.serve())
        self.thread = threading.Thread(target=_run, daemon=True)
        self.thread.start()
        # Wait for readiness by polling root
        base = f"http://{self.host}:{self.port}"
        deadline = time.time() + 5
        while time.time() < deadline:
            try:
                requests.get(base + "/", timeout=0.5)
                return
            except Exception:
                time.sleep(0.1)
        raise RuntimeError("server failed to start")

    def stop(self) -> None:
        if self.server:
            self.server.should_exit = True
        if self.thread:
            self.thread.join(timeout=2)


def test_ssrf_oob_full_flow(tmp_path: Path):
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    oob_events = out_dir / "oob_events.jsonl"

    # Build a minimal SSRF harness app
    app = FastAPI()

    @app.get("/")
    async def root():
        # Page linking to a param endpoint so crawler can discover it
        return (
            "<html><body><a href=\"/proxy?url=http://testphp.vulnweb.com/\">go</a></body></html>"
        )

    @app.get("/proxy")
    async def proxy(url: str):  # type: ignore[override]
        # Server-side fetch (simulated SSRF)
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
                async with session.get(url) as resp:  # pragma: no cover - may 404
                    await resp.text()
        except Exception:
            pass
        return {"fetched": True}

    @app.get("/oob/{token}")
    async def oob(token: str):  # type: ignore[override]
        rec: Dict[str, Any] = {"type": "oob_event", "token": token, "ts": "now", "method": "GET"}
        with oob_events.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        return {"ok": True}

    srv = _Server(app)
    srv.start()
    base_url = f"http://{srv.host}:{srv.port}"

    # Compose config for tester that points OOB base to this harness base URL
    cfg: Dict[str, Any] = {
        "target": {"primary_url": base_url},
        "output": {"directory": str(out_dir)},
        "oob": {"enable": True, "base_url": base_url},
        "crawler": {"respect_robots": False},
        "stealth": {},
        "proxy": {"server": "", "insecure": False},
    }
    evidence = EvidenceStore(cfg, None)

    async def _run():
        tester = BasicSSRFTester(cfg, evidence)
        target_start = base_url + "/proxy?url=http://testphp.vulnweb.com/"
        count = await tester.run(target_start, max_pages=3, max_per_endpoint=2)
        return count

    try:
        findings_count = asyncio.get_event_loop().run_until_complete(_run())
    finally:
        srv.stop()
    # Should capture at least a potential or confirmed SSRF
    assert findings_count >= 1
    # Ensure a finding exists
    findings_file = out_dir / "findings.jsonl"
    assert findings_file.exists()
    content = findings_file.read_text(encoding="utf-8")
    assert "injection.ssrf" in content
    # Ensure OOB event was written
    assert oob_events.exists()
    assert oob_events.read_text(encoding="utf-8").strip() != ""

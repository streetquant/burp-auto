from __future__ import annotations
import asyncio
import json
import socket
import threading
import time
from pathlib import Path
from typing import Any, Dict

import requests
from fastapi import FastAPI, Response
import uvicorn

from abbh.core.storage.evidence_store import EvidenceStore
from abbh.agents.tactical.injection.nosql_injection import NoSQLInjectionTester
from abbh.agents.tactical.injection.ldap_injection import LDAPInjectionTester
from abbh.agents.tactical.injection.xpath_injection import XPathInjectionTester
from abbh.agents.tactical.injection.command_injection import CommandInjectionTester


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
        base = f"http://{self.host}:{self.port}"
        deadline = time.time() + 5
        while time.time() < deadline:
            try:
                requests.get(base + "/healthz", timeout=0.3)
                return
            except Exception:
                time.sleep(0.05)
        raise RuntimeError("server failed to start")

    def stop(self) -> None:
        if self.server:
            self.server.should_exit = True
        if self.thread:
            self.thread.join(timeout=2)


def _cfg(out_dir: Path, base_url: str) -> Dict[str, Any]:
    return {
        "target": {"primary_url": base_url},
        "output": {"directory": str(out_dir)},
        "crawler": {"respect_robots": False},
        "stealth": {},
        "proxy": {"server": "", "insecure": False},
    }


def test_nosql_injection_e2e(tmp_path: Path):
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    app = FastAPI()

    @app.get("/healthz")
    async def healthz():  # type: ignore[override]
        return {"ok": True}

    @app.get("/")
    async def root():  # type: ignore[override]
        return "<a href=\"/search?q=test\">go</a>"

    @app.get("/search")
    async def search(q: str, response: Response):  # type: ignore[override]
        # Simulate a NoSQL error signature when payloads are injected
        body = "ok"
        if ("$ne" in q) or ("$gt" in q) or ("||" in q):
            response.status_code = 500
            body = "MongoError: unknown operator $ne"
        return body

    srv = _Server(app)
    srv.start()
    base_url = f"http://{srv.host}:{srv.port}"

    cfg = _cfg(out_dir, base_url)
    evidence = EvidenceStore(cfg, None)

    async def _run():
        tester = NoSQLInjectionTester(cfg, evidence)
        start = base_url + "/search?q=test"
        return await tester.run(start, max_pages=2, per_base_limit=2)

    try:
        c = asyncio.get_event_loop().run_until_complete(_run())
    finally:
        srv.stop()
    assert c >= 1
    content = (out_dir / "findings.jsonl").read_text(encoding="utf-8")
    assert "injection.nosql" in content


def test_ldap_injection_e2e(tmp_path: Path):
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    app = FastAPI()

    @app.get("/healthz")
    async def healthz():  # type: ignore[override]
        return {"ok": True}

    @app.get("/")
    async def root():  # type: ignore[override]
        return "<a href=\"/login?user=test\">go</a>"

    @app.get("/login")
    async def login(user: str, response: Response):  # type: ignore[override]
        body = "ok"
        if ("uid=" in user) or ("objectclass" in user) or ("cn=" in user):
            response.status_code = 500
            body = "LDAPException: invalid DN syntax"
        return body

    srv = _Server(app)
    srv.start()
    base_url = f"http://{srv.host}:{srv.port}"

    cfg = _cfg(out_dir, base_url)
    evidence = EvidenceStore(cfg, None)

    async def _run():
        tester = LDAPInjectionTester(cfg, evidence)
        start = base_url + "/login?user=test"
        return await tester.run(start, max_pages=2, per_base_limit=2)

    try:
        c = asyncio.get_event_loop().run_until_complete(_run())
    finally:
        srv.stop()
    assert c >= 1
    content = (out_dir / "findings.jsonl").read_text(encoding="utf-8")
    assert "injection.ldap" in content


def test_xpath_injection_e2e(tmp_path: Path):
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    app = FastAPI()

    @app.get("/healthz")
    async def healthz():  # type: ignore[override]
        return {"ok": True}

    @app.get("/")
    async def root():  # type: ignore[override]
        return "<a href=\"/query?x=test\">go</a>"

    @app.get("/query")
    async def query(x: str, response: Response):  # type: ignore[override]
        body = "ok"
        if ("1'='1" in x) or ('"1"="1' in x) or ("count(" in x):
            response.status_code = 500
            body = "XPath: XML parsing error at position 12"
        return body

    srv = _Server(app)
    srv.start()
    base_url = f"http://{srv.host}:{srv.port}"

    cfg = _cfg(out_dir, base_url)
    evidence = EvidenceStore(cfg, None)

    async def _run():
        tester = XPathInjectionTester(cfg, evidence)
        start = base_url + "/query?x=test"
        return await tester.run(start, max_pages=2, per_base_limit=2)

    try:
        c = asyncio.get_event_loop().run_until_complete(_run())
    finally:
        srv.stop()
    assert c >= 1
    content = (out_dir / "findings.jsonl").read_text(encoding="utf-8")
    assert "injection.xpath" in content


def test_cmd_injection_e2e(tmp_path: Path):
    out_dir = tmp_path / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    app = FastAPI()

    @app.get("/healthz")
    async def healthz():  # type: ignore[override]
        return {"ok": True}

    @app.get("/")
    async def root():  # type: ignore[override]
        return "<a href=\"/ping?name=test\">go</a>"

    @app.get("/ping")
    async def ping(name: str, response: Response):  # type: ignore[override]
        body = "pong"
        if (";id" in name) or ("|id" in name) or ("`id`" in name) or ("$(id)" in name):
            response.status_code = 500
            body = "uid=1000 gid=1000 groups=1000(test)"
        return body

    srv = _Server(app)
    srv.start()
    base_url = f"http://{srv.host}:{srv.port}"

    cfg = _cfg(out_dir, base_url)
    evidence = EvidenceStore(cfg, None)

    async def _run():
        tester = CommandInjectionTester(cfg, evidence)
        start = base_url + "/ping?name=test"
        return await tester.run(start, max_pages=2, per_base_limit=2)

    try:
        c = asyncio.get_event_loop().run_until_complete(_run())
    finally:
        srv.stop()
    assert c >= 1
    content = (out_dir / "findings.jsonl").read_text(encoding="utf-8")
    assert "injection.cmdinj" in content

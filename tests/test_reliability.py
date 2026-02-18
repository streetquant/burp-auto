from __future__ import annotations
import asyncio
import time

from abbh.core.utils.cache import LruTtlCache
from abbh.core.utils.circuit_breaker import CircuitBreakerManager
from abbh.core.storage.evidence_store import EvidenceStore


def test_lru_ttl_cache_simple():
    async def _run():
        c = LruTtlCache(max_entries=2)
        await c.set("k1", {"v": 1}, ttl=1)
        v = await c.get("k1")
        assert v == {"v": 1}
        # expire
        await asyncio.sleep(1.1)
        v2 = await c.get("k1")
        assert v2 is None
    asyncio.run(_run())


def test_circuit_breaker_open_half_open_close():
    async def _run():
        cb = CircuitBreakerManager(enabled=True, failure_threshold=2, recovery_time_sec=0.5, half_open_max_calls=1)
        host = "example.com"
        assert await cb.allow(host) is True
        await cb.record_failure(host)
        await cb.record_failure(host)  # should open
        assert await cb.allow(host) is False  # open -> blocked
        # wait to half-open
        await asyncio.sleep(0.6)
        assert await cb.allow(host) is True  # half-open allows 1 probe
        # mark success -> closed
        await cb.record_success(host)
        assert await cb.state(host) == "closed"
    asyncio.run(_run())


def test_evidence_streaming_batch_flush(tmp_path):
    cfg = {
        "output": {"directory": str(tmp_path)},
        "reliability": {"streaming": {"enabled": True, "batch_size": 2, "flush_interval_ms": 0}},
    }
    ev = EvidenceStore(cfg, None)
    async def _run():
        await ev.save_finding(url="http://a", category="t", title="1", details={})
        # not flushed yet (batch_size=2)
        p = tmp_path / "findings.jsonl"
        assert not p.exists() or p.read_text().strip() == ""
        await ev.save_finding(url="http://b", category="t", title="2", details={})
        # flushed
        assert p.exists()
        lines = [ln for ln in p.read_text().splitlines() if ln.strip()]
        assert len(lines) >= 2
        await ev.close()
    asyncio.run(_run())

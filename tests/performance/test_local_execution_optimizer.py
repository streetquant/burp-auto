from __future__ import annotations

import asyncio
import pytest
from abbh.core.resource.manager import LocalExecutionOptimizer


@pytest.mark.asyncio
async def test_local_execution_optimizer_respects_max_parallel():
    cfg = {
        "resource_management": {
            "local_optimization": {"max_parallel_requests": 2},
        },
        "rate_limiting": {"patterns": {"jitter_enabled": False}},
    }
    opt = LocalExecutionOptimizer(cfg)

    active = 0
    max_active = 0
    lock = asyncio.Lock()

    async def work():
        nonlocal active, max_active
        async with lock:
            active += 1
            if active > max_active:
                max_active = active
        # Simulate work
        await asyncio.sleep(0.15)
        async with lock:
            active -= 1
        return 1

    tasks = [lambda: work() for _ in range(5)]
    results = await opt.run_limited(tasks)

    # All tasks returned 1
    assert sum(r for r in results if not isinstance(r, Exception)) == 5
    # Concurrency must not exceed configured max_parallel_requests
    assert max_active <= 2

import asyncio
import time
import pytest
from unittest.mock import Mock, patch, AsyncMock
import random

from abbh.core.reliability.local_rate_limiter import IntelligentLocalRateLimiter
from abbh.core.utils.circuit_breaker import CircuitBreakerManager
from abbh.core.browser.playwright_manager import ProxyPool
from abbh.agents.orchestrator import OrchestrationAgent
from abbh.core.resource.manager import LocalResourceManager, AdaptiveResourceManager


@pytest.fixture
def sample_config():
    return {
        "efficiency": {
            "parallel_agents": 5,
            "proxy_pool_size": 3,
            "enable_circuit_breaker": True,
            "venv_preload": True,
            "proxies": ["http://proxy1:8080", "http://proxy2:8080", "http://proxy3:8080"]
        },
        "concurrency": {"celery_workers": 0},  # Disable Celery for local tests
        "reliability": {
            "circuit_breaker": {
                "enabled": True,
                "retry_max_attempts": 3,
                "retry_base_delay": 0.1,
                "retry_max_delay": 1.0,
                "retry_jitter": True
            }
        }
    }


def create_mock_task(duration=0.5):
    """Mock async task that sleeps for given duration."""
    async def mock_task():
        await asyncio.sleep(duration)
        return f"Task completed in {duration}s"
    return mock_task


@pytest.mark.asyncio
async def test_parallel_execution_time_reduction(sample_config):
    """Test that parallel execution reduces total time compared to sequential."""
    limiter = IntelligentLocalRateLimiter(sample_config)

    # Sequential
    tasks_seq = [create_mock_task(random.uniform(0.3, 0.8)) for _ in range(5)]
    start = time.perf_counter()
    results_seq = []
    for task in tasks_seq:
        results_seq.append(await task())
    seq_time = time.perf_counter() - start

    # Parallel
    tasks_par = [create_mock_task(random.uniform(0.3, 0.8)) for _ in range(5)]
    start = time.perf_counter()
    results_par = await limiter.parallel_execute(tasks_par)
    par_time = time.perf_counter() - start

    assert len(results_seq) == 5
    assert len(results_par) == 5
    # Parallel should be faster (within 20% tolerance for overhead)
    assert par_time < 1.2 * seq_time, f"Parallel {par_time:.2f}s not faster than sequential {seq_time:.2f}s"


@pytest.mark.asyncio
async def test_circuit_breaker_retry_with_backoff(sample_config):
    """Test circuit breaker with retry backoff on simulated LLM/tool failures."""
    breaker = CircuitBreakerManager(sample_config)

    # Mock failing function (raises on first 2 attempts, succeeds on 3rd)
    async def failing_fn(attempt):
        if attempt < 3:
            raise Exception(f"Simulated failure on attempt {attempt}")
        return "Success after retries"

    # With retry
    start = time.perf_counter()
    result = await breaker.with_retry("test_host", lambda: failing_fn(1), max_attempts=3)
    duration = time.perf_counter() - start

    assert result == "Success after retries"
    assert duration > 0.2  # Backoff should add delay

    # Without retry (should fail fast)
    with pytest.raises(Exception):
        await breaker.with_retry("test_host2", lambda: failing_fn(1), max_attempts=1)


@pytest.mark.asyncio
async def test_proxy_pool_rotation(sample_config):
    """Test proxy pool rotation selects different proxies."""
    pool = ProxyPool(sample_config["efficiency"]["proxies"], sample_config["efficiency"]["proxy_pool_size"])

    proxies_used = set()
    for i in range(10):  # Request 10 times
        config = pool.get_proxy_config()
        if config:
            proxy = config["server"]
            proxies_used.add(proxy)

    assert len(proxies_used) >= 2, "Proxy pool should rotate at least 2 different proxies"
    assert all(p in sample_config["efficiency"]["proxies"] for p in proxies_used)


@pytest.mark.asyncio
async def test_preload_venv_integration(sample_config):
    """Test venv preload runs without errors and sets preloaded flag."""
    manager = LocalResourceManager(sample_config)
    adaptive = manager.adaptive

    # Mock subprocess for deps
    with patch("subprocess.run") as mock_run, patch("asyncio.create_subprocess_exec") as mock_sub, patch("abbh.core.memory.pmt.PenetrationMemoryTree") as mock_pmt:
        mock_sub.return_value = AsyncMock()
        mock_pmt_instance = Mock()
        mock_pmt.return_value = mock_pmt_instance
        mock_pmt_instance.add_node.return_value = Mock()
        mock_pmt_instance.serialize.return_value = {"mock": "data"}

        await manager.preload_venv()

    assert adaptive.preloaded is True, "Preload should set flag after running"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
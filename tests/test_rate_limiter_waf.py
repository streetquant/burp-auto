import asyncio
import time
from typing import Any, Dict

from abbh.core.security.rate_limiter import AdaptiveRateLimiter


def test_waf_backoff_on_403_and_body_pattern():
    cfg: Dict[str, Any] = {
        "performance": {"request_rate": 0},
        "stealth": {
            "request_delays": {"min": 0.0, "max": 0.0},
            "waf_backoff": {"initial": 0.1, "max": 0.5, "waf_patterns": [r"blocked", r"access denied"]},
        },
    }
    limiter = AdaptiveRateLimiter(cfg)

    async def _run_sequence():
        # Baseline throttle should be ~0 with no penalty and no jitter
        t0 = time.monotonic()
        await limiter.throttle()
        t1 = time.monotonic()
        assert (t1 - t0) < 0.05

        # Observe 403 -> should set penalty_delay to initial*2 and throttle should sleep roughly that amount
        limiter.observe(headers={}, status=403, body_preview="blocked by waf")
        t0 = time.monotonic()
        await limiter.throttle()
        t1 = time.monotonic()
        assert (t1 - t0) >= 0.09  # allow small jitter in CI clocks

        # Observe body-only WAF hint with 200 -> further exponential backoff up to max
        limiter.observe(headers={}, status=200, body_preview="Access Denied")
        t0 = time.monotonic()
        await limiter.throttle()
        t1 = time.monotonic()
        # Expect >= 0.18 (doubled from ~0.1 to ~0.2) allowing for runtime drift
        assert (t1 - t0) >= 0.18

    asyncio.run(_run_sequence())

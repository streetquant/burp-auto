from __future__ import annotations

import pytest
from pathlib import Path
from typing import Any, Dict

from abbh.core.intelligence.learning.als import EnhancedAdaptiveLearningSystem
from abbh.agents.hierarchical.types import Finding


@pytest.mark.asyncio
async def test_enhanced_als_update_and_predict(tmp_path: Path):
    cfg: Dict[str, Any] = {"output": {"directory": str(tmp_path / "output")}, "learning": {"storage_path": str(tmp_path / "output" / "learning")}}
    als = EnhancedAdaptiveLearningSystem(cfg)

    # Create a synthetic finding attributed to a tool
    f = Finding(
        vulnerability_type="injection.sql",
        endpoint="http://t/?id=1",
        method="GET",
        parameter="id",
        evidence={"pattern": "error"},
        severity="High",
        confidence=0.9,
        discovered_by="sqli_tester",
    )
    context = {"tech_stack": ["php", "mysql"], "application_type": "web", "auth_type": "session", "business_domain": "e-commerce"}

    await als.update_from_assessment({"findings": [f], "context": context})

    # Predict effectiveness for the same context
    eff = als.matrix.predict("sqli_tester", context)
    assert eff.severity_score > 0.0
    assert eff.confidence > 0.0

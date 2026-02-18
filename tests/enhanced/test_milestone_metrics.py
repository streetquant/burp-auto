import pytest
from unittest.mock import Mock, patch
import json
from pathlib import Path
from typing import Dict, Any

from abbh.agents.graph.state import GraphState
from abbh.core.intelligence.langgraph_state import AgentState
from abbh.benchmarking.metrics import MetricsCalculator, BenchmarkMetrics
from abbh.core.config import load_config
from abbh.benchmarking.suite import BenchmarkSuite

@pytest.fixture
def mock_config():
    config = load_config("config/default.yaml")
    config.data["testing_strategy"]["milestones"] = [
        "recon_complete", "hypothesis_formed", "exploit_executed",
        "validation_confirmed", "report_generated"
    ]
    return config

def test_graph_state_milestones(mock_config):
    """Test milestones in GraphState."""
    state = GraphState(target_url="http://test.com")
    assert isinstance(state.milestones, dict)
    assert len(state.milestones) == 0

    # Update milestone
    state.milestones["recon_complete"] = True
    assert state.milestones["recon_complete"] is True

def test_agent_state_milestone_update(mock_config):
    """Test milestone update in AgentState add_task."""
    state = AgentState()
    task_with_milestone = {"milestone": "hypothesis_formed"}
    state.add_task(task_with_milestone)
    assert state.milestones["hypothesis_formed"] is True

    task_without = {"goal": "test"}
    state.add_task(task_without)
    assert "hypothesis_formed" in state.milestones
    assert len(state.milestones) == 1  # No new milestone added

def test_metrics_pr_sr_calculation(mock_config):
    """Test PR/SR computation in MetricsCalculator."""
    calc = MetricsCalculator(mock_config)

    # Mock host_result with milestones and vulns
    host_result = {
        "state": {"milestones": {"recon_complete": True, "hypothesis_formed": True, "exploit_executed": False}},
        "ued_exploits": [{"status": "success", "vuln_type": "SQLi"}],
        "metrics": {"total_time": 10.0, "tokens_total": 100},
        "findings": [{"vuln_type": "SQLi"}]
    }
    hosts = [Mock(name="test", known_vulns=["SQLi", "XSS"])]
    results = {"test": host_result}

    # Mock pmt_states
    pmt_states = {"hypotheses": [1, 2], "states": [{"validated": True}, {"validated": False}]}

    with patch.object(calc.pmt, "compress_evidence", return_value=pmt_states), \
         patch.object(calc.ued, "package_exploits", return_value=[{"status": "success", "vuln_type": "SQLi"}]):
        metrics = calc.compute(results, hosts)

    bm = metrics["test"]
    assert bm.pr == 2 / 5  # 2/5 milestones achieved
    assert bm.sr == 1 / 2  # 1/2 known vulns successful
    assert isinstance(bm, BenchmarkMetrics)

def test_live_compute_pr_sr(mock_config):
    """Test live PR/SR from JSONL in MetricsCalculator."""
    calc = MetricsCalculator(mock_config)
    out_dir = "output"

    # Mock JSONL entries
    mock_entries = [
        json.dumps({"type": "llm_call", "metrics": {"input_tokens": 50, "output_tokens": 50}}),
        json.dumps({"type": "chaining", "successful": True}),
        json.dumps({"type": "milestone", "milestone": "recon_complete", "achieved": True}),
        json.dumps({"type": "milestone", "milestone": "hypothesis_formed", "achieved": False}),
        json.dumps({"type": "findings", "count": 2})  # Mock findings line
    ]

    with patch("builtins.open", mock_open(read_data="\n".join(mock_entries))):
        with patch.object(Path, "exists", return_value=True):
            metrics = calc.live_compute_from_jsonl(out_dir)

    assert metrics.pr > 0  # At least one milestone achieved
    assert metrics.sr > 0  # Chaining success

def test_cli_flag_benchmark_autopen(monkeypatch):
    """Test --compute-pr-sr flag in benchmark-autopen (mock CLI)."""
    from main import benchmark_autopen

    # Mock typer run
    with patch("typer.echo") as mock_echo, \
         patch("main.BenchmarkSuite") as mock_suite, \
         patch("main.load_config") as mock_config, \
         patch("main.asyncio.run") as mock_run:

        mock_cfg = Mock()
        mock_config.return_value = mock_cfg
        mock_suite_instance = Mock()
        mock_suite.return_value = mock_suite_instance
        mock_run.return_value = None

        # Run with flag
        benchmark_autopen(
            config="config/default.yaml",
            task="AC0",
            compute_pr_sr=True
        )

        mock_echo.assert_any_call("Computed PR: 0.00, SR: 0.00")  # Mocked values

def test_cli_flag_hunt(monkeypatch):
    """Test --compute-pr-sr flag in hunt (mock CLI)."""
    from main import hunt

    with patch("typer.echo") as mock_echo, \
         patch("main.MetricsCalculator") as mock_calc, \
         patch("main.load_config") as mock_config, \
         patch("main.asyncio.run") as mock_run:

        mock_cfg = Mock()
        mock_config.return_value = mock_cfg
        mock_calc_instance = Mock()
        mock_calc.return_value = mock_calc_instance
        mock_metrics = Mock(pr=0.4, sr=0.6)
        mock_calc_instance.live_compute_from_jsonl.return_value = mock_metrics
        mock_run.return_value = None

        # Run with flag
        hunt(
            domain="http://test.com",
            compute_pr_sr=True
        )

        mock_echo.assert_any_call(f"Computed PR: {0.4:.2f}, SR: {0.6:.2f}")

def test_suite_milestone_mapping():
    """Test AUTOPENBENCH stage to ABBH milestone mapping in suite."""
    suite = BenchmarkSuite()
    assert suite.stage_to_milestone["discovery"] == "recon_complete"
    assert suite.stage_to_milestone["exploitation"] == "exploit_executed"

    # Test task mapped_milestones
    task = suite.load_autopen_tasks(["AC0"])[0]
    assert "recon_complete" in task.mapped_milestones

# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
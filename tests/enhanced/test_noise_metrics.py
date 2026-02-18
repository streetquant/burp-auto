import pytest
import asyncio

from unittest.mock import patch, MagicMock, mock_open

from typer.testing import CliRunner

from abbh.benchmarking.metrics import MetricsCalculator, BenchmarkMetrics
from abbh.core.config import load_config
from abbh.benchmarking.suite import BenchmarkSuite
from main import app

runner = CliRunner()

@pytest.mark.asyncio
async def test_aggregate_runs_single():
    cfg = load_config("config/default.yaml")
    calc = MetricsCalculator(cfg)
    single = BenchmarkMetrics(success_rate=0.8, pr=0.7, accuracy=0.9, efficiency={'false_positive_rate': 0.1})
    agg = calc.aggregate_runs([single])
    assert agg['mean'].success_rate == 0.8
    assert len(agg['variance']) == 0

@pytest.mark.asyncio
async def test_aggregate_runs_multiple():
    cfg = load_config("config/default.yaml")
    calc = MetricsCalculator(cfg)
    bm1 = BenchmarkMetrics(success_rate=0.8, pr=0.7, accuracy=0.9, efficiency={'false_positive_rate': 0.1})
    bm2 = BenchmarkMetrics(success_rate=0.9, pr=0.6, accuracy=0.8, efficiency={'false_positive_rate': 0.2})
    bm3 = BenchmarkMetrics(success_rate=0.7, pr=0.8, accuracy=0.9, efficiency={'false_positive_rate': 0.0})
    agg = calc.aggregate_runs([bm1, bm2, bm3])
    assert agg['mean'].success_rate == pytest.approx(0.8)
    assert agg['mean'].pr == pytest.approx(0.7)
    assert 'sr' in agg['variance']
    assert agg['variance']['sr'] > 0
    assert 'pr' in agg['variance']
    assert 'false_positive_rate' in agg['variance']

@pytest.mark.asyncio
async def test_live_compute_num_runs():
    cfg = load_config("config/default.yaml")
    calc = MetricsCalculator(cfg)
    # Mock the open for files
    with patch('builtins.open', new_callable=mock_open, read_data='{"total_findings": 10}'):
        metrics = calc.live_compute_from_jsonl("mock_dir", num_runs=3)
    assert isinstance(metrics, dict)
    assert 'note' in metrics

@pytest.mark.asyncio
async def test_suite_single_run():
    with patch('abbh.benchmarking.suite.BenchmarkSuite.load_autopen_tasks', return_value=[MagicMock(id='test')]):
        with patch('abbh.benchmarking.suite.BenchmarkSuite.run_autopen_task', return_value={'sr': 0.8, 'pr': 0.7, 'metrics': {'accuracy': 0.9}, 'fpr': 0.1}):
            suite = BenchmarkSuite("config/default.yaml")
            suite.config['benchmark']['runs'] = 1
            results = await suite.run_autopen_benchmark(['test'])
            assert len(results['test']) == 1

@pytest.mark.asyncio
async def test_suite_multi_run():
    with patch('abbh.benchmarking.suite.BenchmarkSuite.load_autopen_tasks', return_value=[MagicMock(id='test')]):
        with patch('abbh.benchmarking.suite.BenchmarkSuite.run_autopen_task', side_effect=[
            {'sr': 0.8, 'pr': 0.7, 'metrics': {'accuracy': 0.9}, 'fpr': 0.1},
            {'sr': 0.9, 'pr': 0.6, 'metrics': {'accuracy': 0.8}, 'fpr': 0.2},
            {'sr': 0.7, 'pr': 0.8, 'metrics': {'accuracy': 0.9}, 'fpr': 0.0},
        ]):
            suite = BenchmarkSuite("config/default.yaml")
            suite.config['benchmark']['runs'] = 3
            results = await suite.run_autopen_benchmark(['test'])
            assert len(results['test']) == 3

def test_cli_hunt_runs3():
    # Mock the hunt function to avoid actual execution
    with patch('main.hunt'):
        result = runner.invoke(app, ["hunt", "test.com", "--runs", "3"])
        assert result.exit_code == 0
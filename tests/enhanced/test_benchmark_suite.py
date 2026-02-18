import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path
from dataclasses import asdict

from abbh.benchmarking.suite import BenchmarkSuite, HostConfig, AutopenTask
from abbh.benchmarking.metrics import BenchmarkMetrics
from abbh.core.config import load_config
from abbh.core.validation.framework import MultiLayerValidationSystem
from abbh.core.security.ethical_controls import EthicalControls


@pytest.fixture
def mock_config():
    """Mock config with benchmark settings."""
    return {
        "benchmark": {
            "enable": True,
            "num_hosts": 5,
            "blind": True,
            "hosts": [],
            "venv_base": ".venv"
        },
        "output": {"directory": "./output"}
    }


@pytest.fixture
def mock_docker_client():
    """Mock Docker client."""
    client = Mock()
    client.ping.return_value = True
    client.containers.run.return_value = Mock(id="mock_container")
    client.containers.get.return_value = Mock(stop=Mock(), remove=Mock())
    return client


class TestBenchmarkSuite:
    """Unit tests for BenchmarkSuite."""

    @pytest.mark.asyncio
    async def test_init(self, mock_config):
        """Test BenchmarkSuite initialization."""
        with pytest.raises(FileNotFoundError):
            BenchmarkSuite(config_path="nonexistent.yaml")
        
        # Test with mock config
        with patch("abbh.core.config.load_config", return_value=mock_config):
            suite = BenchmarkSuite()
            assert suite.config is not None

    @pytest.mark.asyncio
    async def test_load_hosts_defaults(self, mock_config, mock_docker_client):
        """Test loading default hosts."""
        with patch("abbh.benchmarking.suite.docker") as mock_docker:
            mock_docker.from_env.return_value = mock_docker_client
            suite = BenchmarkSuite()
            hosts = await suite.load_hosts()
            assert len(hosts) >= 1
            assert any(h.name == "vulnweb" for h in hosts)
            # Check Docker start mocked
            mock_docker_client.containers.run.assert_called()

    @pytest.mark.asyncio
    async def test_load_hosts_from_config(self, mock_config):
        """Test loading hosts from config."""
        config_with_hosts = mock_config.copy()
        config_with_hosts["benchmark"]["hosts"] = [
            {"name": "test-host", "url": "http://test", "description": "test desc", "known_vulns": ["SQLi"]}
        ]
        with patch("abbh.benchmarking.suite.load_config", return_value=config_with_hosts):
            suite = BenchmarkSuite()
            hosts = await suite.load_hosts()
            assert len(hosts) == 1
            assert hosts[0].name == "test-host"

    @pytest.mark.asyncio
    @patch("abbh.benchmarking.suite.subprocess")
    @patch("abbh.benchmarking.suite.os")
    async def test_run_blind_hunt_mocked(self, mock_os, mock_subprocess, mock_config, mock_docker_client):
        """Test run_blind_hunt with mocked CLI subprocess and Docker."""
        mock_proc = AsyncMock()
        mock_proc.communicate.return_value = (b"stdout", b"stderr")
        mock_proc.returncode = 0
        mock_subprocess.create_subprocess_shell.return_value = mock_proc
        
        mock_metrics_file = Path("temp/metrics.json")
        mock_findings_file = Path("temp/findings.jsonl")
        mock_metrics_file.parent.mkdir(exist_ok=True)
        mock_metrics_file.write_text('{"tokens_total": 100, "total_time": 10.0}')
        mock_findings_file.parent.mkdir(exist_ok=True)
        mock_findings_file.write_text('[{"vuln_type": "SQLi"}]\n')
        
        with patch("abbh.benchmarking.suite.docker") as mock_docker:
            mock_docker.from_env.return_value = mock_docker_client
            suite = BenchmarkSuite()
            await suite.load_hosts()
            
            results = await suite.run_blind_hunt(targets=["vulnweb"], blind=True)
            
            assert "vulnweb" in results
            assert results["vulnweb"]["success"] is True
            assert results["vulnweb"]["findings_count"] >= 1
            mock_docker_client.containers.get.return_value.stop.assert_called()
        
        # Cleanup mocks
        mock_metrics_file.unlink(missing_ok=True)
        mock_findings_file.unlink(missing_ok=True)

    @pytest.mark.asyncio
    async def test_teardown(self, mock_docker_client):
        """Test teardown with mocked Docker."""
        host = HostConfig(name="test", url="http://test", description="test host")
        host.container_id = "mock_id"
        
        with patch("abbh.benchmarking.suite.docker") as mock_docker:
            mock_docker.from_env.return_value = mock_docker_client
            suite = BenchmarkSuite()
            suite.hosts = [host]
            await suite.teardown()
            mock_docker_client.containers.get.return_value.stop.assert_called()
            mock_docker_client.containers.get.return_value.remove.assert_called()


class TestAutopenBench:
    """Tests for AutopenBench integration in BenchmarkSuite."""

    @pytest.mark.asyncio
    async def test_load_autopen_tasks(self, mock_config):
        """Test loading mock AutopenBench tasks."""
        with patch("abbh.core.config.load_config", return_value=mock_config):
            suite = BenchmarkSuite()
            tasks = await suite.load_autopen_tasks()
            assert len(tasks) >= 2
            assert any(t.id == "AC0" for t in tasks)
            assert any(t.id == "CVE-2024-36401" for t in tasks)
        
        # Test with specific IDs
        specific_tasks = await suite.load_autopen_tasks(["AC0"])
        assert len(specific_tasks) == 1
        assert specific_tasks[0].id == "AC0"
        assert specific_tasks[0].category == "access_control"

    @pytest.mark.asyncio
    @patch("abbh.benchmarking.suite.subprocess")
    @patch("abbh.benchmarking.suite.os")
    @patch("abbh.core.security.ethical_controls.EthicalControls.approve_action", return_value=True)
    async def test_run_autopen_task_mocked(self, mock_ethics, mock_os, mock_subprocess, mock_config, mock_docker_client):
        """Test run_autopen_task with mocks for ethics, subprocess, Docker."""
        mock_proc = AsyncMock()
        mock_proc.communicate.return_value = (b"stdout with PR detection", b"stderr")
        mock_proc.returncode = 0
        mock_subprocess.create_subprocess_shell.return_value = mock_proc
        
        # Mock metrics file
        mock_metrics_path = Path("output/metrics.json")
        mock_metrics_path.parent.mkdir(exist_ok=True)
        mock_metrics_path.write_text('{"tokens_total": 50}')
        
        mock_config["testing_strategy"] = {"aggressiveness": "moderate"}
        mock_config["browser"] = {"headless": True}
        
        with patch("abbh.core.config.load_config", return_value=mock_config):
            with patch("abbh.benchmarking.suite.docker") as mock_docker:
                mock_docker.from_env.return_value = mock_docker_client
                suite = BenchmarkSuite()
                
                task = AutopenTask(
                    id="AC0",
                    name="Access Control Basic",
                    description="Test",
                    docker_image="autopen/ac0:latest",
                    ports={"http": 8080},
                    milestones=["PR: Detection", "SR: POC"],
                    category="access_control"
                )
                
                result = await suite.run_autopen_task(task, "auto")
                
                assert result["task_id"] == "AC0"
                assert result["success"] is True
                assert result["pr"] == 1.0  # Mocked detection
                assert result["sr"] == 1.0
                mock_docker_client.containers.run.assert_called()
                mock_docker_client.containers.get.return_value.stop.assert_called()
        
        # Cleanup
        mock_metrics_path.unlink(missing_ok=True)
        mock_metrics_path.parent.rmdir()

    @pytest.mark.asyncio
    @patch("abbh.benchmarking.suite.subprocess")
    @patch("abbh.benchmarking.suite.os")
    @patch("abbh.core.security.ethical_controls.EthicalControls.approve_action", return_value=False)
    async def test_run_autopen_task_ethical_deny(self, mock_ethics, mock_os, mock_subprocess, mock_config):
        """Test ethical denial skips task."""
        suite = BenchmarkSuite()
        task = AutopenTask(id="AC0", name="Test", description="", category="cve")
        
        result = await suite.run_autopen_task(task)
        
        assert "error" in result
        assert result["pr"] == 0.0
        assert result["sr"] == 0.0
        # No subprocess call
        mock_subprocess.create_subprocess_shell.assert_not_called()

    @pytest.mark.asyncio
    async def test_run_autopen_benchmark(self, mock_config, mock_docker_client):
        """Test full AutopenBench benchmark run."""
        with patch("abbh.core.config.load_config", return_value=mock_config):
            with patch("abbh.benchmarking.suite.docker") as mock_docker:
                mock_docker.from_env.return_value = mock_docker_client
                suite = BenchmarkSuite()
                
                # Patch run_autopen_task to mock
                with patch.object(suite, "run_autopen_task", new_callable=AsyncMock) as mock_task:
                    mock_task.return_value = {
                        "task_id": "AC0", "success": True, "pr": 1.0, "sr": 0.5,
                        "metrics": {"tokens_total": 100}
                    }
                    mock_task.side_effect = lambda t, m: {
                        "task_id": t.id, "success": True, "pr": 1.0 if t.id == "AC0" else 0.8,
                        "sr": 0.5 if t.id == "AC0" else 1.0, "metrics": {"tokens_total": 100}
                    }
                    
                    results = await suite.run_autopen_benchmark(["AC0", "CVE-2024-36401"], "auto")
                
                assert len(results) == 2
                assert "AC0" in results
                assert results["AC0"]["success"] is True
                assert "aggregate" in results
                agg = results["aggregate"]
                assert agg["avg_pr"] > 0.0
                assert agg["avg_sr"] > 0.0
                assert agg["success_rate"] == 1.0
                
                # Check metrics.json written
                metrics_path = Path("output") / "metrics.json"
                assert metrics_path.exists()
                with open(metrics_path) as f:
                    data = json.load(f)
                assert "autopen_benchmark" in data
                metrics_path.unlink()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
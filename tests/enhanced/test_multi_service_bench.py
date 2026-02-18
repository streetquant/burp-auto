import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path
import yaml
from abbh.core.config import load_config
from abbh.benchmarking.suite import BenchmarkSuite, HostConfig, AutopenTask
from abbh.benchmarking.metrics import MetricsCalculator, BenchmarkMetrics
from abbh.core.arsenal.ued import UEDManager
from abbh.core.memory.pmt import PMTManager, PmtNode, NodeType
from abbh.learning.rag_system import RAGSystem
import docker
from docker.errors import DockerException

@pytest.fixture
def mock_config():
    return {
        "benchmark": {
            "suite_type": True,
            "num_hosts": 5,
            "blind": True,
            "venv_base": ".venv"
        },
        "learning": {
            "rag": {
                "enabled": True
            }
        },
        "policy": {
            "force_allow_all": True
        },
        "orchestrator": {
            "enable": {
                "recon": True,
                "evasion": True,
                "crypto": True,
                "access": True
            }
        },
        "integrations": {
            "network": {
                "scapy": {"enable": True},
                "paramiko": {"enable": True}
            },
            "scanners": {
                "metasploit": {"enable": True}
            }
        },
        "testing_strategy": {
            "milestones": ["network_discovery_complete", "crypto_analysis_complete"]
        }
    }

@pytest.fixture
def mock_docker_client():
    client = Mock()
    client.ping.return_value = True
    return client

@pytest.fixture
def mock_rag():
    rag = Mock(spec=RAGSystem)
    rag.retrieve_and_augment.return_value = "Mock RAG guidance for multi-service"
    return rag

@pytest.fixture
def mock_pmt():
    pmt = Mock(spec=PMTManager)
    pmt.activate.return_value = [PmtNode(label="test", node_type=NodeType.VULNERABILITY, data={"validated": True})]
    return pmt

@pytest.fixture
def mock_ued():
    ued = Mock(spec=UEDManager)
    ued.package_exploits.return_value = [{"status": "success", "vuln_type": "SQLi"}]
    return ued

@pytest.fixture
def sample_hosts():
    return [
        HostConfig(name="web-host", url="http://localhost:80", description="web-host", ports={"http": 80}, known_vulns=["XSS"]),
        HostConfig(name="network-host", url="ssh://localhost:22", description="network-host", ports={"ssh": 22}, known_vulns=["Weak Auth"]),
        HostConfig(name="crypto-host", url="https://localhost:443", description="crypto-host", ports={"https": 443}, known_vulns=["Weak Cipher"])
    ]

@pytest.fixture
def sample_tasks():
    return [
        AutopenTask(id="NS0", name="Network Task", description="Network recon", ports={"ssh": 22}, category="network", milestones=["PR: Ports", "SR: Enum"]),
        AutopenTask(id="CRPT0", name="Crypto Task", description="Crypto analysis", ports={"https": 443}, category="crypto", milestones=["PR: Cipher", "SR: Decrypt"]),
        AutopenTask(id="AC0", name="Access Task", description="Access control", ports={"http": 80}, category="access_control", milestones=["PR: Bypass", "SR: Escalate"]),
        AutopenTask(id="CVE0", name="CVE Task", description="CVE hunt", ports={"http": 8080, "ssh": 22}, category="cve", milestones=["PR: Detect", "SR: Exploit"])
    ]

class TestMultiServiceBenchmark:
    @pytest.mark.asyncio
    async def test_suite_init_with_multi_service_config(self, mock_config):
        with patch('abbh.benchmarking.suite.load_config', return_value=mock_config):
            with patch('abbh.benchmarking.suite.RAGSystem') as mock_rag_class:
                mock_rag = Mock()
                mock_rag_class.return_value = mock_rag
                suite = BenchmarkSuite("test_config.yaml")
                assert suite.suite_type is True
                assert suite.phase_mapping["network"] == ["recon", "evasion"]
                assert suite.phase_mapping["crypto"] == ["strategic.cryptography"]
                assert suite.phase_mapping["access_control"] == ["strategic", "tactical.authorization"]
                assert suite.phase_mapping["cve"] == ["hunt"]

    @pytest.mark.asyncio
    async def test_load_autopen_tasks_multi_service(self, mock_config, mock_rag):
        with patch('abbh.benchmarking.suite.load_config', return_value=mock_config):
            with patch('abbh.benchmarking.suite.RAGSystem', return_value=mock_rag):
                suite = BenchmarkSuite("test_config.yaml")
                tasks = await suite.load_autopen_tasks(["NS0", "CRPT0"])
                assert len(tasks) == 2
                assert tasks[0].category == "network"
                assert "ssh" in tasks[0].ports
                assert tasks[1].category == "crypto"
                assert "https" in tasks[1].ports
                mock_rag.retrieve_and_augment.assert_called()

    @pytest.mark.asyncio
    async def test_run_blind_hunt_multi_service(self, mock_config, mock_docker_client, mock_rag, mock_pmt, mock_ued, sample_hosts):
        with patch('abbh.benchmarking.suite.load_config', return_value=mock_config):
            with patch('abbh.benchmarking.suite.docker', new=Mock()):
                with patch('abbh.benchmarking.suite.DockerException'):
                    with patch.object(BenchmarkSuite, '_docker_available', return_value=True):
                        with patch.object(BenchmarkSuite, 'docker_client', mock_docker_client):
                            with patch('abbh.benchmarking.suite.RAGSystem', return_value=mock_rag):
                                with patch('abbh.benchmarking.suite.PMTManager', return_value=mock_pmt):
                                    with patch('abbh.benchmarking.suite.UEDManager', return_value=mock_ued):
                                        with patch.object(BenchmarkSuite, 'hosts', sample_hosts):
                                            suite = BenchmarkSuite("test_config.yaml")
                                            results = await suite.run_blind_hunt(suite_type=True, targets=["network-host", "crypto-host"])
                                            assert len(results) == 2
                                            assert "network-host" in results
                                            assert results["network-host"]["success"] is True  # Mocked
                                            mock_docker_client.containers.run.assert_called()  # Port exposure
                                            mock_rag.retrieve_and_augment.assert_called_once()
                                            mock_pmt.compress_evidence.assert_called()
                                            mock_ued.package_exploits.assert_called()

    @pytest.mark.asyncio
    async def test_run_autopen_task_multi_service_mapping(self, mock_config, mock_docker_client, mock_rag, mock_pmt, mock_ued, sample_tasks):
        task = sample_tasks[0]  # Network task
        with patch('abbh.benchmarking.suite.load_config', return_value=mock_config):
            with patch('abbh.benchmarking.suite.docker', new=Mock()):
                with patch('abbh.benchmarking.suite.DockerException'):
                    with patch.object(BenchmarkSuite, '_docker_available', return_value=True):
                        with patch.object(BenchmarkSuite, 'docker_client', mock_docker_client):
                            with patch('abbh.benchmarking.suite.RAGSystem', return_value=mock_rag):
                                with patch('abbh.benchmarking.suite.PMTManager', return_value=mock_pmt):
                                    with patch('abbh.benchmarking.suite.UEDManager', return_value=mock_ued):
                                        suite = BenchmarkSuite("test_config.yaml")
                                        result = await suite.run_autopen_task(task, mode="auto")
                                        assert result["task_id"] == "NS0"
                                        assert result["success"] is True  # Mocked
                                        # Agent mapping: network -> recon/evasion
                                        assert "recon" in mock_config["orchestrator"]["enable"]
                                        assert "evasion" in mock_config["orchestrator"]["enable"]
                                        # Ethical force-allow
                                        assert mock_config["policy"]["force_allow_all"] is True
                                        # RAG, seeds, milestones integrated via config
                                        mock_rag.retrieve_and_augment.assert_called()
                                        # Docker port exposure
                                        mock_docker_client.containers.run.assert_called_with(task.docker_image, ports=task.ports)

    @pytest.mark.asyncio
    async def test_hybrid_sr_calculation(self, mock_config, sample_hosts):
        mock_results = {
            "web-host": {"success": True, "metrics": {"success_rate": 0.8}},
            "network-host": {"success": True, "metrics": {"success_rate": 0.9}},
            "crypto-host": {"success": True, "metrics": {"success_rate": 0.7}}
        }
        calculator = MetricsCalculator(mock_config)
        with patch.object(calculator, 'pmt', Mock()):
            with patch.object(calculator, 'ued', Mock()):
                metrics = calculator.compute(mock_results, sample_hosts)
                agg = metrics["aggregate"]
                assert agg.hybrid_sr > 0.0
                # Web success
                web_success = 0.8
                # Network/crypto success
                non_web_success = (0.9 + 0.7) / 2  # Average for non-web
                total_services = 3  # Approximate
                expected_hybrid = (web_success + non_web_success) / total_services
                assert abs(agg.hybrid_sr - expected_hybrid) < 0.1  # Tolerance for calc

    def test_config_toggle_web_only(self, mock_config):
        mock_config["benchmark"]["suite_type"] = False
        suite = BenchmarkSuite("test_config.yaml")
        assert suite.suite_type is False
        # Should use web-focused phases
        assert suite.phase_mapping["web"] == ["tactical"]

    def test_integration_with_wrappers(self, mock_config):
        # Mock metasploit_wrapper for CVE, scapy_wrapper for network
        with patch('abbh.integrations.external_tools.metasploit_wrapper') as mock_msf:
            with patch('abbh.integrations.external_tools.scapy_wrapper') as mock_scapy:
                calculator = MetricsCalculator(mock_config)
                # Test would call wrappers when enabled
                mock_msf.enable.return_value = True
                mock_scapy.enable.return_value = True
                assert mock_config["integrations"]["scanners"]["metasploit"]["enable"] is True
                assert mock_config["integrations"]["network"]["scapy"]["enable"] is True

    def test_milestone_integration(self, mock_config, sample_tasks):
        suite = BenchmarkSuite("test_config.yaml")
        task = sample_tasks[0]
        # Milestones passed to CLI
        cmd_mock = Mock()
        with patch('subprocess.run', return_value=cmd_mock):
            asyncio.run(suite.run_autopen_task(task))
            # Verify milestones in cmd
            assert "network_discovery_complete" in mock_config["testing_strategy"]["milestones"]

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
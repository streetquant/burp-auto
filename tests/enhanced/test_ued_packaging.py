import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from pathlib import Path
from abbh.core.arsenal.ued import UnifiedExploitDescriptor, extract_from_repo, package_exploit, build_module
from abbh.core.config import load_config
from abbh.integrations.llm.gemini_client import GeminiClient


@pytest.fixture
def mock_config():
    return load_config("config/default.yaml")


@pytest.mark.asyncio
async def test_extract_from_repo(mock_config):
    """Test extracting UED from a mock GitHub repo."""
    with patch("requests.get") as mock_get:
        # Mock GitHub API response
        mock_get.side_effect = [
            Mock(status_code=200, json=lambda: [{"name": "exploit.py", "download_url": "http://mock/file.py"}]),
            Mock(status_code=200, text="def exploit(): pass\n# SQLi PoC")
        ]
        
        # Mock Gemini
        mock_gemini = AsyncMock()
        mock_gemini.generate_json.return_value = {
            "language": "python",
            "base_image": "python:3.10",
            "code_dependencies": ["requests"],
            "main_script": "exploit.py",
            "parameters": {"target": "http://example.com"},
            "exploit_steps": ["Run exploit"],
            "browser_payloads": []  # No web vuln
        }
        with patch("abbh.core.arsenal.ued.GeminiClient", return_value=mock_gemini):
            ued = await extract_from_repo("https://github.com/mock/exploit", "config/default.yaml")
        
        assert ued.language == "python"
        assert ued.base_image == "python:3.10"
        mock_gemini.generate_json.assert_called_once()


def test_package_exploit(mock_config):
    """Test packaging UED into Dockerfile and manual."""
    ued = UnifiedExploitDescriptor(
        language="python",
        base_image="python:3.10",
        code_dependencies=["requests"],
        main_script="exploit.py",
        parameters={"target": "http://example.com"},
        setup_steps=["pip install requests"],
        exploit_steps=["python exploit.py"],
        browser_payloads=["<script>alert(1)</script>"]  # Web vuln example
    )
    
    with patch("abbh.core.arsenal.ued.GeminiClient") as mock_gemini_class:
        mock_gemini = mock_gemini_class.return_value
        mock_gemini.generate = Mock(return_value="# Manual\nSetup: pip install\nUsage: python exploit.py")
        dockerfile, manual = package_exploit(ued, "./temp_dir", "config/default.yaml")
        
        assert dockerfile.exists()
        assert "FROM python:3.10" in dockerfile.read_text()
        assert "RUN pip install requests" in dockerfile.read_text()
        assert manual.exists()
        assert "# Manual" in manual.read_text()


def test_build_module():
    """Test Docker build with mock subprocess."""
    module_dir = Path("./temp_dir")
    module_dir.mkdir(exist_ok=True)
    (module_dir / "Dockerfile").write_text("FROM alpine")
    
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")
        success = build_module(module_dir, "test-image:latest")
        assert success is True
        mock_run.assert_called_once()
    
    # Test failure
    with patch("subprocess.run") as mock_run_fail:
        mock_run_fail.return_value = Mock(returncode=1, stdout="", stderr="Error")
        success = build_module(module_dir, "fail-image:latest")
        assert success is False

    # Cleanup
    import shutil
    shutil.rmtree(module_dir)


def test_ued_serialization():
    """Test UED JSON serialization."""
    ued = UnifiedExploitDescriptor(
        language="js",
        browser_payloads=["alert(1)"],
        parameters={"payload": "xss"}
    )
    json_str = ued.to_json()
    assert '"language": "js"' in json_str
    assert '"browser_payloads": ["alert(1)"]' in json_str
    
    restored = UnifiedExploitDescriptor.from_json(json_str)
    assert restored.language == "js"
    assert restored.browser_payloads == ["alert(1)"]


if __name__ == "__main__":
    pytest.main([__file__])
import pytest
import subprocess
import json
from pytest_httpserver import HTTPServer
from unittest.mock import patch, Mock
import os
from abbh.core.storage.evidence_store import EvidenceStore  # For checking findings

@pytest.fixture
def httpserver_listen_address():
    """Fixture for HTTPServer listen address."""
    return ('127.0.0.1', 0)  # Dynamic port

@pytest.fixture
def mock_evidence_store():
    """Mock EvidenceStore to check if findings are logged."""
    store = Mock(spec=EvidenceStore)
    store.add_finding.return_value = True
    return store

def test_smoke_end_to_end_basic_auth(httpserver: HTTPServer, mock_evidence_store, tmp_path):
    """Simple smoke test: CLI hunt on mock target with Basic Auth, check findings logged."""
    # Setup mock server with Basic Auth protected endpoint
    mock_target = f"http://127.0.0.1:{httpserver.port}"
    username, password = 'testuser', 'testpass'
    auth_header = f'Basic {base64.b64encode(f"{username}:{password}".encode()).decode()}'
    
    # Mock endpoint that requires Basic Auth and returns vulnerable response
    @httpserver.expect_request('/protected', method='GET', headers={'Authorization': auth_header})
    def protected_handler(request):
        return HTTPServer.GET_RESPONSE, 200, {'Content-Type': 'text/html'}, b'<form action="/login">Vulnerable form</form>'
    
    httpserver.add_callback(protected_handler)
    
    # Setup temp config for test
    config_path = tmp_path / 'test_config.yaml'
    config_content = f"""
basic_auth:
  username: {username}
  password: {password}
rate_limit:
  requests_per_minute: 10
force_allow_unsafe: false
    """
    config_path.write_text(config_content)
    
    # Patch environment or config to use temp config; assume main.py uses --config flag or default
    with patch.dict(os.environ, {'CONFIG_PATH': str(config_path)}):
        # Patch EvidenceStore to use mock
        with patch('abbh.core.storage.evidence_store.EvidenceStore', return_value=mock_evidence_store):
            # Run CLI hunt command via subprocess
            # Assuming main.py CLI: python main.py hunt --target <url> --config <path> --verbose
            cmd = [
                'python', 'main.py', 'hunt',
                '--target', mock_target,
                '--config', str(config_path),
                '--basic-auth', f'{username}:{password}',
                '--verbose'
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)))
            
            # Assert CLI runs without errors (exit code 0)
            assert result.returncode == 0, f"CLI failed: {result.stderr}"
            
            # Assert findings were logged (mock called)
            mock_evidence_store.add_finding.assert_called()  # At least one finding added
            # Optionally check logs for auth propagation or findings
            assert 'Basic Auth' in result.stdout or 'finding' in result.stdout.lower()

def test_smoke_end_to_end_login_form(httpserver: HTTPServer, mock_evidence_store, tmp_path):
    """Smoke test for form-login with Playwright on mock target, check session cookie sharing."""
    # Setup mock server with login form
    mock_target = f"http://127.0.0.1:{httpserver.port}"
    
    # Mock login page
    @httpserver.expect_request('/login', method='GET')
    def login_handler(request):
        return HTTPServer.GET_RESPONSE, 200, {'Content-Type': 'text/html'}, b"""
        <form method="POST" action="/login">
            <input name="username" value="admin">
            <input name="password" value="admin">
            <button type="submit">Login</button>
        </form>
        """
    
    # Mock POST login success with cookie
    @httpserver.expect_request('/login', method='POST', query_string='username=admin&password=admin')
    def post_login_handler(request):
        return HTTPServer.RESPONSE, 302, {'Set-Cookie': 'session=abc123; Path=/', 'Location': '/dashboard'}, b''
    
    # Mock dashboard
    @httpserver.expect_request('/dashboard', method='GET', headers={'Cookie': 'session=abc123'})
    def dashboard_handler(request):
        return HTTPServer.GET_RESPONSE, 200, {'Content-Type': 'text/html'}, b'Dashboard - Potential vuln'
    
    httpserver.add_callback(login_handler)
    httpserver.add_callback(post_login_handler)
    httpserver.add_callback(dashboard_handler)
    
    # Temp config for login
    config_path = tmp_path / 'test_login.yaml'
    config_content = """
browser:
  login:
    url: /login
    username: admin
    password: admin
    submit_selector: 'button[type="submit"]'
    success_indicator: 'Dashboard'
    """
    config_path.write_text(config_content)
    
    with patch.dict(os.environ, {'CONFIG_PATH': str(config_path)}):
        with patch('abbh.core.storage.evidence_store.EvidenceStore', return_value=mock_evidence_store):
            # Run CLI with login flag
            cmd = [
                'python', 'main.py', 'hunt',
                '--target', mock_target,
                '--config', str(config_path),
                '--login',  # Assuming --login flag triggers form login
                '--verbose'
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)))
            
            assert result.returncode == 0
            mock_evidence_store.add_finding.assert_called()  # Findings from post-login scan
            assert 'session' in result.stdout or 'Dashboard' in result.stdout
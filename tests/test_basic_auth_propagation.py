import pytest
from unittest.mock import Mock, patch, MagicMock
import base64
from abbh.core.context.application_context import ApplicationContext
from abbh.agents.strategic.access_control import AccessControlAgent
from abbh.agents.tactical.client_side.csrf_testing import BasicCSRFAssessor
from abbh.agents.tactical.race_condition_agent import RaceConditionAgent

@pytest.fixture
def mock_config():
    """Mock config with Basic Auth credentials from context."""
    config = Mock()
    config.basic_auth = {
        'username': 'testuser',
        'password': 'testpass'
    }
    return config

@pytest.fixture
def mock_context(mock_config):
    """Mock ApplicationContext with basic_auth enabled."""
    context = ApplicationContext()
    context.cfg = mock_config.basic_auth  # Pass the basic_auth dict as the config for get_auth_header
    return context

@patch('requests.Session')  # Mock requests to check headers
def test_access_control_basic_auth_propagation(mock_session, mock_context):
    """Verify Basic Auth headers added in access_control.py from config/context."""
    # Mock config with basic_auth to test header propagation
    mock_request = MagicMock()
    mock_session.return_value.request.return_value = mock_request
    
    agent = AccessControlAgent(config=mock_config, evidence=Mock())
    # Simulate a request call; adjust based on actual method, e.g., agent.test_endpoint('http://testphp.vulnweb.com/')
    agent.test_endpoint('http://testphp.vulnweb.com/')  # Assuming method name
    
    # Assert Authorization header is present and correct
    call_args = mock_session.return_value.request.call_args
    headers = call_args[1]['headers']
    assert 'Authorization' in headers
    assert headers['Authorization'] == f'Basic {mock_context.get_auth_header.return_value}'

@patch('requests.Session')
def test_csrf_testing_basic_auth_propagation(mock_session, mock_context):
    """Verify Basic Auth headers propagated in csrf_testing.py."""
    # Mock config with basic_auth to test header propagation in CSRF tests
    mock_request = MagicMock()
    mock_session.return_value.request.return_value = mock_request
    
    agent = CSRFTestingAgent(context=mock_context)
    # Simulate CSRF test request; adjust based on actual method
    agent.perform_csrf_test('http://testphp.vulnweb.com/', 'POST')  # Assuming method
    
    call_args = mock_session.return_value.request.call_args
    headers = call_args[1]['headers']
    assert 'Authorization' in headers
    assert headers['Authorization'] == f'Basic {mock_context.get_auth_header.return_value}'

@patch('requests.Session')
def test_race_condition_basic_auth_propagation(mock_session, mock_context):
    """Verify Basic Auth headers in race_condition.py from context."""
    # Mock config with basic_auth to test header propagation in race conditions
    mock_request = MagicMock()
    mock_session.return_value.request.return_value = mock_request
    
    agent = RaceConditionAgent(context=mock_context)
    # Simulate race condition test; adjust based on actual method
    agent.test_race_condition('http://testphp.vulnweb.com/', 'resource')  # Assuming method
    
    call_args = mock_session.return_value.request.call_args
    headers = call_args[1]['headers']
    assert 'Authorization' in headers
    assert headers['Authorization'] == f'Basic {mock_context.get_auth_header.return_value}'
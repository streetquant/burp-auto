import pytest
from unittest.mock import Mock, patch
from time import sleep
from abbh.core.context.application_context import ApplicationContext
from abbh.core.security.rate_limiter import AdaptiveRateLimiter

@pytest.fixture
def mock_config():
    """Mock config with rate limit settings, e.g., 5 requests per minute per node."""
    config = Mock()
    config.rate_limit = {
        'requests_per_minute': 5,
        'per_node': True
    }
    return config

@pytest.fixture
def mock_context(mock_config):
    """Mock ApplicationContext with rate limit config."""
    context = Mock(spec=ApplicationContext)
    context.config = mock_config
    return context

@patch('time.time')  # Mock time to control rate limiting simulation
def test_rate_limiter_throttling_within_limit(mock_time, mock_context):
    """Test that requests within the config rate are allowed per node."""
    # Mock time to simulate requests within limit (e.g., 5 in under 60s)
    mock_time.side_effect = [0, 1, 2, 3, 4]  # 5 calls in quick succession
    
    limiter = AdaptiveRateLimiter(context=mock_context, node_id='test_node')
    
    # Simulate 5 allowed requests
    for _ in range(5):
        allowed = limiter.acquire('test_endpoint')
        assert allowed is True  # Should allow within limit
    
    # Assert no blocking occurred
    assert mock_time.call_count == 5

@patch('time.time')
def test_rate_limiter_throttling_exceed_limit(mock_time, mock_context):
    """Test throttling when exceeding config rate per node."""
    # Mock time: first 5 quick, then 6th should be blocked until 'minute' passes
    mock_time.side_effect = [0, 1, 2, 3, 4, 5, 65]  # 6th call after 60s
    
    limiter = AdaptiveRateLimiter(context=mock_context, node_id='test_node')
    
    # First 5 allowed
    for _ in range(5):
        allowed = limiter.acquire('test_endpoint')
        assert allowed is True
    
    # 6th should be blocked (assuming strict per-minute reset)
    allowed = limiter.acquire('test_endpoint')
    assert allowed is False  # Throttled
    
    # After '60s', 7th allowed
    allowed = limiter.acquire('test_endpoint')
    assert allowed is True

@patch('time.time')
def test_rate_limiter_per_node_isolation(mock_time, mock_context):
    """Verify rate limiting is isolated per node."""
    # Mock time for two nodes
    mock_time.side_effect = [0, 1, 2, 3, 4, 0, 1]  # Node1: 5 quick, Node2: 2 quick
    
    limiter1 = AdaptiveRateLimiter(context=mock_context, node_id='node1')
    limiter2 = AdaptiveRateLimiter(context=mock_context, node_id='node2')
    
    # Node1: 5 allowed
    for _ in range(5):
        assert limiter1.acquire('test_endpoint') is True
    
    # Node2: Still allows its own quota
    assert limiter2.acquire('test_endpoint') is True
    assert limiter2.acquire('test_endpoint') is True
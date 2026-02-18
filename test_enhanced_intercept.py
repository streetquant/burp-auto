#!/usr/bin/env python3
"""
Test script to verify the enhanced HTTP traffic interception capabilities.
"""
import asyncio
import tempfile
import json
from pathlib import Path

from abbh.intercept.proxy_service import TrafficInterceptProxy, ProxyConfig
from abbh.intercept.traffic_filter import TrafficFilter, create_default_filter
from abbh.analyzers.status_code_analyzer import StatusCodeAnalyzer


async def test_websocket_interception():
    """Test WebSocket interception functionality."""
    print("Testing WebSocket interception...")
    
    # Create a temporary storage path
    with tempfile.TemporaryDirectory() as temp_dir:
        storage_path = Path(temp_dir) / "test_interactions.db"
        
        # Create proxy with WebSocket interception enabled
        config = ProxyConfig(
            host="127.0.0.1",
            port=8081,  # Use a different port to avoid conflicts
            storage_path=str(storage_path),
            enable_websocket_intercept=True,
            max_body_size=1024 # Test body size optimization
        )
        
        proxy = TrafficInterceptProxy(config)
        
        # Verify config values are set correctly
        assert proxy.config.enable_websocket_intercept == True
        assert proxy.config.max_body_size == 1024
        
        print("✓ WebSocket interception configuration verified")
        
        # Test creating a mock WebSocket interaction
        websocket_interaction = {
            'timestamp': 1234567890.123,
            'type': 'websocket',
            'url': 'ws://example.com/ws',
            'direction': 'to_server',
            'content_type': 'text',
            'content': 'Hello WebSocket!',
            'length': 15
        }
        
        # Add it to the traffic store
        store = await proxy.get_traffic_store()
        interaction_id = await store.add_interaction(websocket_interaction)
        
        print(f"✓ WebSocket interaction added with ID: {interaction_id}")
        
        # Retrieve the interaction
        retrieved_interactions = await store.get_all_interactions()
        websocket_found = any(interaction.get('type') == 'websocket' for interaction in retrieved_interactions)
        
        assert websocket_found, "WebSocket interaction not found in store"
        print("✓ WebSocket interaction retrieved successfully")


async def test_traffic_filter():
    """Test traffic filtering functionality."""
    print("Testing traffic filtering...")
    
    # Create a traffic filter
    tf = TrafficFilter()
    
    # Add some rules
    tf.add_host_rule("*.example.com", allow=True)
    tf.add_host_rule("*.badhost.com", allow=False)
    tf.add_path_rule("/api/*", allow=True)
    tf.add_path_rule("/static/*", allow=False)
    tf.add_method_rule("GET", allow=True)
    tf.add_method_rule("POST", allow=True)
    tf.add_content_type_rule("image/*", allow=False)
    tf.add_content_type_rule("text/html", allow=True)
    
    # Test interactions
    allowed_interaction = {
        'request': {
            'method': 'GET',
            'url': 'https://api.example.com/users',
            'headers': {'content-type': 'application/json'},
            'body': '{}'
        },
        'response': {
            'status_code': 200,
            'headers': {'content-type': 'application/json'},
            'body': '{"result": "success"}'
        },
        'timestamp': 1234567890.123
    }
    
    blocked_by_host = {
        'request': {
            'method': 'GET',
            'url': 'https://evil.badhost.com/malicious',
            'headers': {},
            'body': ''
        },
        'response': {
            'status_code': 200,
            'headers': {},
            'body': 'bad content'
        },
        'timestamp': 1234567890.123
    }
    
    blocked_by_path = {
        'request': {
            'method': 'GET',
            'url': 'https://api.example.com/static/image.jpg',
            'headers': {},
            'body': ''
        },
        'response': {
            'status_code': 200,
            'headers': {'content-type': 'image/jpeg'},
            'body': 'image data'
        },
        'timestamp': 1234567890.123
    }
    
    # Test filtering
    assert tf.should_intercept(allowed_interaction) == True, "Allowed interaction was blocked"
    assert tf.should_intercept(blocked_by_host) == False, "Blocked interaction was allowed (by host)"
    assert tf.should_intercept(blocked_by_path) == False, "Blocked interaction was allowed (by path)"
    
    print("✓ Traffic filtering working correctly")


async def test_body_size_optimization():
    """Test body size optimization."""
    print("Testing body size optimization...")
    
    # Create proxy with size limit
    config = ProxyConfig(max_body_size=50)  # Limit to 50 characters
    proxy = TrafficInterceptProxy(config)
    
    # Create a long request body
    long_body = "x" * 100  # 100 'x' characters
    interaction = {
        'request': {
            'method': 'POST',
            'url': 'https://example.com/api',
            'headers': {},
            'body': long_body
        },
        'response': {
            'status_code': 200,
            'headers': {},
            'body': long_body
        },
        'timestamp': 1234567890.123
    }
    
    # Add to store - this should truncate the bodies
    store = await proxy.get_traffic_store()
    await store.add_interaction(interaction)
    
    # Get all interactions and verify truncation
    interactions = await store.get_all_interactions()
    if interactions:
        stored_interaction = interactions[0]
        req_body = stored_interaction['request']['body']
        resp_body = stored_interaction['response']['body']
        
        # Should be truncated with the ...[truncated] suffix
        assert len(req_body) <= 57  # 50 + len("...[truncated]")
        assert len(resp_body) <= 57  # 50 + len("...[truncated]")
        assert "...[truncated]" in req_body or len(req_body) <= 50
        assert "...[truncated]" in resp_body or len(resp_body) <= 50
        
        print("✓ Body size optimization working correctly")


async def test_status_code_analyzer():
    """Test status code analyzer functionality."""
    print("Testing status code analyzer...")
    
    analyzer = StatusCodeAnalyzer()
    
    # Create some test interactions
    interactions = [
        {
            'request': {
                'method': 'GET',
                'url': 'https://example.com/200',
                'headers': {},
                'body': ''
            },
            'response': {
                'status_code': 200,
                'headers': {},
                'body': 'success',
                'elapsed': 0.1
            },
            'timestamp': 1234567890.123
        },
        {
            'request': {
                'method': 'GET',
                'url': 'https://example.com/404',
                'headers': {},
                'body': ''
            },
            'response': {
                'status_code': 404,
                'headers': {},
                'body': 'not found',
                'elapsed': 0.1
            },
            'timestamp': 1234567890.124
        },
        {
            'request': {
                'method': 'GET',
                'url': 'https://example.com/500',
                'headers': {},
                'body': ''
            },
            'response': {
                'status_code': 500,
                'headers': {},
                'body': 'server error',
                'elapsed': 0.1
            },
            'timestamp': 1234567890.125
        },
        {
            'request': {
                'method': 'GET',
                'url': 'https://example.com/418',  # Unusual code
                'headers': {},
                'body': ''
            },
            'response': {
                'status_code': 418,  # I'm a teapot
                'headers': {},
                'body': 'teapot',
                'elapsed': 0.1
            },
            'timestamp': 1234567890.126
        }
    ]
    
    # Analyze the interactions
    results = analyzer.analyze_interactions(interactions)
    
    # Verify results
    assert results['total_requests'] == 4
    assert results['status_code_distribution'][200] == 1
    assert results['status_code_distribution'][404] == 1
    assert results['status_code_distribution'][500] == 1
    assert results['status_code_distribution'][418] == 1
    
    # Check categories
    assert results['category_distribution']['2xx'] == 1
    assert results['category_distribution']['4xx'] == 1
    assert results['category_distribution']['5xx'] == 1
    
    # Check unusual codes
    assert 418 in results['unusual_status_codes']
    
    print("✓ Status code analyzer working correctly")


async def test_proxy_with_custom_filter():
    """Test proxy with custom traffic filter."""
    print("Testing proxy with custom traffic filter...")
    
    # Create a custom filter
    custom_filter = TrafficFilter()
    custom_filter.add_host_rule("*.test.com", allow=True)
    custom_filter.add_host_rule("*.block.com", allow=False)
    
    # Create proxy with custom filter
    config = ProxyConfig()
    proxy = TrafficInterceptProxy(config, traffic_filter=custom_filter)
    
    # Test that the filter is properly set
    assert proxy.traffic_filter is not None
    print("✓ Custom traffic filter applied to proxy")


async def main():
    """Run all tests."""
    print("Running enhanced interception tests...\n")
    
    await test_websocket_interception()
    print()
    
    await test_traffic_filter()
    print()
    
    await test_body_size_optimization()
    print()
    
    await test_status_code_analyzer()
    print()
    
    await test_proxy_with_custom_filter()
    print()
    
    print("All tests passed! ✓")


if __name__ == "__main__":
    asyncio.run(main())
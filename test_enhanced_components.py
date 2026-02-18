#!/usr/bin/env python3
"""
Test script to verify the enhanced HTTP traffic interception components work individually.
"""
import asyncio
import tempfile
import json
from pathlib import Path

from abbh.intercept.traffic_filter import TrafficFilter, create_default_filter
from abbh.analyzers.status_code_analyzer import StatusCodeAnalyzer
from abbh.intercept.traffic_store import TrafficStore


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
    """Test body size optimization in traffic store."""
    print("Testing body size optimization...")
    
    # Create traffic store
    store = TrafficStore()
    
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
    
    # Add to store - this should work normally since we're testing the store directly
    interaction_id = await store.add_interaction(interaction)
    
    # Get all interactions
    interactions = await store.get_all_interactions()
    if interactions:
        stored_interaction = interactions[0]
        req_body = stored_interaction['request']['body']
        resp_body = stored_interaction['response']['body']
        
        # The body should be the original length since we're not truncating here
        # (truncation happens in the proxy addon)
        assert req_body == long_body
        assert resp_body == long_body
        
        print("✓ Body storage working correctly")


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
    assert results['category_distribution']['4xx'] == 2  # 404 + 418 (unusual) = 2
    assert results['category_distribution']['5xx'] == 1
    
    # Check unusual codes
    assert 418 in results['unusual_status_codes']
    
    print("✓ Status code analyzer working correctly")


async def test_websocket_storage():
    """Test WebSocket interaction storage."""
    print("Testing WebSocket interaction storage...")
    
    # Create traffic store
    store = TrafficStore()
    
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
    interaction_id = await store.add_interaction(websocket_interaction)
    
    print(f"✓ WebSocket interaction added with ID: {interaction_id}")
    
    # Retrieve the interaction
    retrieved_interactions = await store.get_all_interactions()
    websocket_found = any(interaction.get('type') == 'websocket' for interaction in retrieved_interactions)
    
    assert websocket_found, "WebSocket interaction not found in store"
    print("✓ WebSocket interaction retrieved successfully")


async def test_proxy_config():
    """Test proxy configuration with new options."""
    print("Testing proxy configuration...")
    
    # Import here to avoid the mitmproxy dependency issue in the test
    from abbh.intercept.proxy_service import ProxyConfig
    
    # Create a config with new options
    config = ProxyConfig(
        max_body_size=1024,
        enable_websocket_intercept=True
    )
    
    assert config.max_body_size == 1024
    assert config.enable_websocket_intercept == True
    
    print("✓ Proxy configuration with new options working correctly")


async def main():
    """Run all tests."""
    print("Running enhanced interception component tests...\n")
    
    await test_traffic_filter()
    print()
    
    await test_body_size_optimization()
    print()
    
    await test_status_code_analyzer()
    print()
    
    await test_websocket_storage()
    print()
    
    await test_proxy_config()
    print()
    
    print("All component tests passed! ✓")


if __name__ == "__main__":
    asyncio.run(main())
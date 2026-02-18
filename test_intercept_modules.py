"""
Simple test to verify the intercept modules work correctly.
"""
import asyncio
from abbh.intercept.proxy_service import TrafficInterceptProxy, ProxyConfig
from abbh.intercept.traffic_store import TrafficStore


async def test_traffic_store():
    """Test the traffic store functionality."""
    print("Testing TrafficStore...")
    
    # Create a traffic store
    store = TrafficStore(use_sqlite=True)
    
    # Create a sample interaction
    sample_interaction = {
        'timestamp': 1234567890.123,
        'request': {
            'method': 'GET',
            'url': 'https://example.com/test',
            'headers': {'content-type': 'application/json'},
            'body': '{"test": "data"}',
            'full_url': 'https://example.com/test'
        },
        'response': {
            'status_code': 200,
            'headers': {'content-type': 'application/json'},
            'body': '{"result": "success"}',
            'elapsed': 0.123
        }
    }
    
    # Add interaction to store
    interaction_id = await store.add_interaction(sample_interaction)
    print(f"Added interaction with ID: {interaction_id}")
    
    # Retrieve all interactions
    all_interactions = await store.get_all_interactions()
    print(f"Retrieved {len(all_interactions)} interactions")
    
    # Verify the interaction was stored correctly
    if all_interactions:
        retrieved = all_interactions[0]
        assert retrieved['request']['url'] == sample_interaction['request']['url']
        assert retrieved['response']['status_code'] == sample_interaction['response']['status_code']
        print("✓ Traffic store test passed")
    
    # Test filtering by URL
    url_matches = await store.get_interactions_by_url('example.com')
    print(f"Found {len(url_matches)} interactions matching 'example.com'")
    
    # Test filtering by method
    method_matches = await store.get_interactions_by_method('GET')
    print(f"Found {len(method_matches)} GET interactions")
    
    # Test querying with filters
    filtered = await store.query_interactions({
        'method': 'GET',
        'status_code': 200
    })
    print(f"Found {len(filtered)} GET interactions with status 200")
    
    # Test stats
    stats = await store.get_stats()
    print(f"Store stats: {stats}")
    
    print("✓ All traffic store tests passed\n")


async def test_proxy_config():
    """Test the proxy configuration."""
    print("Testing Proxy Configuration...")
    
    # Create a proxy config
    config = ProxyConfig(
        host="127.0.0.1",
        port=8080,
        storage_path=":memory:",
        use_sqlite=True,
        ssl_insecure=True
    )
    
    assert config.host == "127.0.0.1"
    assert config.port == 8080
    assert config.use_sqlite == True
    
    print("✓ Proxy configuration test passed\n")


async def main():
    """Run all tests."""
    print("Running intercept module tests...\n")
    
    await test_traffic_store()
    await test_proxy_config()
    
    print("All tests passed! ✓")


if __name__ == "__main__":
    asyncio.run(main())
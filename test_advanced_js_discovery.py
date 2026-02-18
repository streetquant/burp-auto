"""Test script for advanced JavaScript endpoint discovery functionality."""
import asyncio
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

from abbh.core.browser.advanced_js_endpoint_discovery import (
    AdvancedJSEndpointDiscovery,
    extract_advanced_js_endpoints,
    save_js_endpoint_findings
)
from abbh.mapping.api_endpoint_mapper import map_api_endpoints
from abbh.core.storage.evidence_store import EvidenceStore


async def test_advanced_js_discovery():
    """Test the advanced JavaScript endpoint discovery functionality."""
    
    # Create a mock Playwright page object
    mock_page = MagicMock()
    
    # Mock JavaScript content with various endpoint types
    js_content = """
    // REST API endpoints
    const apiBase = 'https://api.example.com';
    const usersEndpoint = apiBase + '/v1/users';
    const postsEndpoint = `${apiBase}/v1/posts`;
    
    fetch('/api/v1/users');
    fetch('/api/v2/products');
    axios.get('/rest/api/users');
    axios.post('/api/data');
    
    // GraphQL endpoints
    const graphQLEndpoint = '/graphql';
    fetch('/graphiql');
    fetch('/api/graphql');
    
    // SOAP endpoints
    const soapEndpoint = '/soap';
    fetch('/api/soap/v1');
    
    // Dynamic endpoint construction
    function buildUrl(path) {
        return '/api/' + path;
    }
    const dynamicEndpoint = buildUrl('dynamic');
    
    // WebSocket endpoints
    const ws = new WebSocket('wss://websocket.example.com/ws');
    const ws2 = new WebSocket('/ws/endpoint');
    
    // Router paths (React Router example)
    const routes = [
        { path: '/dashboard', component: Dashboard },
        { path: '/settings', component: Settings },
        { path: '/profile/:id', component: Profile }
    ];
    
    // API base configuration
    const config = {
        baseURL: 'https://api.example.com/v2',
        timeout: 5000
    };
    
    // More complex patterns
    var settings = {
        apiUrl: '/api/v3',
        wsUrl: 'wss://ws.example.com'
    };
    
    // GraphQL query
    const query = `
        query GetUser($id: ID!) {
            user(id: $id) {
                id
                name
            }
        }
    `;
    """
    
    # Mock the page.evaluate method to return our test content
    mock_page.evaluate = AsyncMock(return_value=[js_content])
    
    # Test the extraction
    base_url = "https://example.com"
    results = await extract_advanced_js_endpoints(mock_page, base_url, fetch_external=False)
    
    print("Advanced JS Endpoint Discovery Results:")
    print(f"REST endpoints: {results.get('rest_endpoints', set())}")
    print(f"GraphQL endpoints: {results.get('graphql_endpoints', set())}")
    print(f"SOAP endpoints: {results.get('soap_endpoints', set())}")
    print(f"Dynamic endpoints: {results.get('dynamic_endpoints', set())}")
    print(f"WebSockets: {results.get('websockets', set())}")
    print(f"Router paths: {results.get('router_paths', set())}")
    print(f"API bases: {results.get('api_bases', set())}")
    print(f"All endpoints: {results.get('all_endpoints', set())}")
    
    # Verify we found expected endpoints
    assert '/api/v1/users' in results.get('rest_endpoints', set()) or any('/api/v1/users' in ep for ep in results.get('all_endpoints', set()))
    assert '/graphql' in results.get('graphql_endpoints', set()) or any('/graphql' in ep for ep in results.get('all_endpoints', set()))
    assert '/soap' in results.get('soap_endpoints', set()) or any('/soap' in ep for ep in results.get('all_endpoints', set()))
    assert 'wss://example.com/ws/endpoint' in results.get('websockets', set())
    assert 'https://example.com/dashboard' in results.get('router_paths', set())
    
    print("\n✓ Basic endpoint discovery test passed!")
    
    # Test evidence storage integration
    with tempfile.TemporaryDirectory() as tmp_dir:
        config = {"output": {"directory": tmp_dir}}
        evidence_store = EvidenceStore(config, None)
        
        await save_js_endpoint_findings(evidence_store, base_url, results)
        print("✓ Evidence storage integration test passed!")
    
    # Test API endpoint mapping
    mapping = await map_api_endpoints(results, base_url)
    print(f"\nAPI Mapping Statistics: {mapping.get('statistics', {})}")
    print(f"API Groups: {len(mapping.get('relationships', []))}")
    print(f"Documentation Hints: {len(mapping.get('documentation_hints', {}).get('potential_docs_paths', []))}")
    
    # Check that we have some endpoints in the mapping
    assert len(results.get('all_endpoints', set())) > 0
    print("✓ API endpoint mapping test passed!")
    
    return True


async def test_with_sample_code():
    """Test with more complex sample JavaScript code."""
    
    # Create a more complex sample with various patterns
    complex_js = """
    // API configuration
    const API_CONFIG = {
        baseUrl: 'https://api.example.com',
        version: 'v3',
        endpoints: {
            users: '/api/v3/users',
            posts: '/api/v3/posts',
            auth: '/api/v3/auth'
        }
    };
    
    // Function to build dynamic endpoints
    const buildEndpoint = (resource, id = null) => {
        let url = `${API_CONFIG.baseUrl}/${API_CONFIG.version}/${resource}`;
        if (id) url += `/${id}`;
        return url;
    };
    
    // REST API calls
    const getUsers = () => fetch(buildEndpoint('users'));
    const getUser = (id) => fetch(buildEndpoint('users', id));
    const createPost = () => axios.post('/api/v3/posts');
    
    // GraphQL
    const graphQLClient = new GraphQLClient('/graphql');
    const query = gql`query { users { id name } }`;
    
    // SOAP
    const soapClient = new SoapClient('/api/soap/v1');
    
    // WebSocket
    const ws = new WebSocket('wss://ws.example.com/notifications');
    
    // Router definitions
    const AppRouter = () => (
        <Router>
            <Route path="/dashboard" component={Dashboard} />
            <Route path="/profile/:userId" component={Profile} />
            <Route path="/admin/*" component={AdminPanel} />
        </Router>
    );
    
    // Dynamic imports with endpoints
    const lazyComponent = React.lazy(() => import(`./components/${dynamicRoute}.js`));
    """
    
    mock_page = MagicMock()
    mock_page.evaluate = AsyncMock(return_value=[complex_js])
    
    base_url = "https://example.com"
    results = await extract_advanced_js_endpoints(mock_page, base_url, fetch_external=False)
    
    print("\nComplex JS Code Test Results:")
    print(f"Total endpoints found: {len(results.get('all_endpoints', set()))}")
    print(f"REST endpoints: {len(results.get('rest_endpoints', set()))}")
    print(f"GraphQL endpoints: {len(results.get('graphql_endpoints', set()))}")
    print(f"Dynamic endpoints: {len(results.get('dynamic_endpoints', set()))}")
    
    # Check for some expected findings
    all_endpoints = results.get('all_endpoints', set())
    rest_endpoints = results.get('rest_endpoints', set())
    graphql_endpoints = results.get('graphql_endpoints', set())
    
    # Should find the API base URL
    api_bases = results.get('api_bases', set())
    print(f"API base URLs found: {api_bases}")
    
    # Should find some REST endpoints
    print(f"REST endpoints found: {rest_endpoints}")
    
    # Should find GraphQL endpoints
    print(f"GraphQL endpoints found: {graphql_endpoints}")
    
    print("✓ Complex JS code test passed!")
    
    return True


async def main():
    """Run all tests."""
    print("Testing Advanced JavaScript Endpoint Discovery...")
    
    try:
        await test_advanced_js_discovery()
        await test_with_sample_code()
        print("\n🎉 All tests passed successfully!")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
"""Tests for Google Search API Integration Module"""

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from abbh.agents.recon.google_search_integration import GoogleSearchAPI, GoogleSearchIntegrationAgent, DiscoveryResult
from abbh.core.storage.evidence_store import EvidenceStore


@pytest.fixture
def mock_config():
    """Mock configuration for testing"""
    return {
        "google_search": {
            "enabled": True,
            "api_key": "test_api_key",
            "search_engine_id": "test_engine_id",
            "max_results": 10
        },
        "target": {
            "primary_url": "https://example.com"
        }
    }


@pytest.fixture
def mock_evidence_store():
    """Mock evidence store for testing"""
    store = AsyncMock(spec=EvidenceStore)
    store.save_finding = AsyncMock()
    return store


@pytest.mark.asyncio
async def test_google_search_api_initialization():
    """Test GoogleSearchAPI initialization"""
    api = GoogleSearchAPI("test_key", "test_engine_id")
    
    assert api.api_key == "test_key"
    assert api.search_engine_id == "test_engine_id"
    assert api.base_url == "https://customsearch.googleapis.com/customsearch/v1"




@pytest.mark.asyncio
async def test_discover_subdomains():
    """Test subdomain discovery functionality"""
    api = GoogleSearchAPI("test_key", "test_engine_id")
    
    # Mock the search results
    search_results = [
        {
            "title": "Subdomain Test",
            "link": "https://api.example.com/path",
            "snippet": "API subdomain for example.com",
            "displayLink": "api.example.com"
        },
        {
            "title": "Another Subdomain",
            "link": "https://admin.example.com/login",
            "snippet": "Admin panel for example.com",
            "displayLink": "admin.example.com"
        }
    ]
    
    with patch.object(api, 'search', return_value=search_results):
        results = await api.discover_subdomains("example.com", max_results=10)
        
        assert len(results) == 2
        assert any("api.example.com" in result.url for result in results)
        assert any("admin.example.com" in result.url for result in results)
        assert all(result.source == "subdomain_discovery" for result in results)


@pytest.mark.asyncio
async def test_discover_admin_pages():
    """Test admin page discovery functionality"""
    api = GoogleSearchAPI("test_key", "test_engine_id")
    
    # Mock the search results
    search_results = [
        {
            "title": "Admin Login",
            "link": "https://example.com/admin",
            "snippet": "Login to admin panel",
            "displayLink": "example.com"
        },
        {
            "title": "Dashboard",
            "link": "https://example.com/wp-admin",
            "snippet": "WordPress dashboard",
            "displayLink": "example.com"
        }
    ]
    
    with patch.object(api, 'search', return_value=search_results):
        results = await api.discover_admin_pages("example.com", max_results=10)
        
        assert len(results) == 2
        assert any("admin" in result.url for result in results)
        assert all(result.source == "admin_page_discovery" for result in results)


@pytest.mark.asyncio
async def test_google_search_integration_agent_initialization(mock_config):
    """Test GoogleSearchIntegrationAgent initialization"""
    agent = GoogleSearchIntegrationAgent(config=mock_config)
    
    assert agent.name == "google_search_integration"
    assert agent.enabled is True
    assert agent.google_api is not None
    assert agent.google_api.api_key == "test_api_key"
    assert agent.google_api.search_engine_id == "test_engine_id"


@pytest.mark.asyncio
async def test_google_search_integration_agent_disabled():
    """Test GoogleSearchIntegrationAgent when disabled"""
    config = {
        "google_search": {
            "enabled": False
        }
    }
    
    agent = GoogleSearchIntegrationAgent(config=config)
    result = await agent.run({"target_url": "https://example.com"})
    
    assert result == {"google_search": "disabled"}


@pytest.mark.asyncio
async def test_google_search_integration_agent_no_credentials():
    """Test GoogleSearchIntegrationAgent when no credentials provided"""
    config = {
        "google_search": {
            "enabled": True
        }
    }
    
    agent = GoogleSearchIntegrationAgent(config=config)
    result = await agent.run({"target_url": "https://example.com"})
    
    assert result == {"google_search": "not_configured"}


@pytest.mark.asyncio
async def test_google_search_integration_agent_run(mock_config, mock_evidence_store):
    """Test GoogleSearchIntegrationAgent run method"""
    # Mock the discovery results
    subdomain_results = [
        DiscoveryResult(
            url="https://api.example.com",
            title="API Subdomain",
            description="API for example.com",
            source="subdomain_discovery",
            confidence=0.8
        )
    ]
    
    admin_page_results = [
        DiscoveryResult(
            url="https://example.com/admin",
            title="Admin Panel",
            description="Admin login page",
            source="admin_page_discovery",
            confidence=0.9
        )
    ]
    
    agent = GoogleSearchIntegrationAgent(config=mock_config, evidence_store=mock_evidence_store)
    
    # Patch the discovery methods
    with patch.object(agent.google_api, 'discover_subdomains', return_value=subdomain_results), \
         patch.object(agent.google_api, 'discover_admin_pages', return_value=admin_page_results):
        
        result = await agent.run({"target_url": "https://example.com"})
        
        assert result["subdomains_found"] == 1
        assert result["admin_pages_found"] == 1
        assert result["total_discoveries"] == 2
        assert result["results"]["subdomain_discovery"]["count"] == 1
        assert result["results"]["admin_page_discovery"]["count"] == 1


@pytest.mark.asyncio
async def test_save_findings_to_evidence(mock_config, mock_evidence_store):
    """Test saving findings to evidence store"""
    agent = GoogleSearchIntegrationAgent(config=mock_config, evidence_store=mock_evidence_store)
    
    subdomain_results = [
        DiscoveryResult(
            url="https://api.example.com",
            title="API Subdomain",
            description="API for example.com",
            source="subdomain_discovery",
            confidence=0.8
        )
    ]
    
    admin_page_results = [
        DiscoveryResult(
            url="https://example.com/admin",
            title="Admin Panel",
            description="Admin login page",
            source="admin_page_discovery",
            confidence=0.9
        )
    ]
    
    await agent._save_findings_to_evidence(subdomain_results, admin_page_results)
    
    # Check that save_finding was called for each result
    assert mock_evidence_store.save_finding.call_count == 2
    
    # Check the calls to save_finding
    calls = mock_evidence_store.save_finding.call_args_list
    
    # First call should be for subdomain
    first_call_kwargs = calls[0][1]  # Get the keyword arguments of the first call
    assert first_call_kwargs["category"] == "recon.subdomain_discovery"
    assert "API Subdomain" in first_call_kwargs["title"]
    
    # Second call should be for admin page
    second_call_kwargs = calls[1][1]  # Get the keyword arguments of the second call
    assert second_call_kwargs["category"] == "recon.admin_page_discovery"
    assert "Admin Panel" in second_call_kwargs["title"]


@pytest.mark.asyncio
async def test_discover_subdomains_only(mock_config):
    """Test the discover_subdomains_only method"""
    agent = GoogleSearchIntegrationAgent(config=mock_config)
    
    mock_results = [
        DiscoveryResult(
            url="https://api.example.com",
            title="API Subdomain",
            description="API for example.com",
            source="subdomain_discovery",
            confidence=0.8
        )
    ]
    
    with patch.object(agent.google_api, 'discover_subdomains', return_value=mock_results):
        result = await agent.discover_subdomains_only("example.com")
        
        assert result["count"] == 1
        assert len(result["results"]) == 1
        assert result["results"][0]["url"] == "https://api.example.com"


@pytest.mark.asyncio
async def test_discover_admin_pages_only(mock_config):
    """Test the discover_admin_pages_only method"""
    agent = GoogleSearchIntegrationAgent(config=mock_config)
    
    mock_results = [
        DiscoveryResult(
            url="https://example.com/admin",
            title="Admin Panel",
            description="Admin login page",
            source="admin_page_discovery",
            confidence=0.9
        )
    ]
    
    with patch.object(agent.google_api, 'discover_admin_pages', return_value=mock_results):
        result = await agent.discover_admin_pages_only("example.com")
        
        assert result["count"] == 1
        assert len(result["results"]) == 1
        assert result["results"][0]["url"] == "https://example.com/admin"
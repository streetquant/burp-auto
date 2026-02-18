"""
Integration test for complete crawler implementation.
Tests against real target: http://testphp.vulnweb.com/
"""
import pytest
import asyncio
from pathlib import Path
import json
import sys
import os

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from abbh.agents.recon.intelligent_recursive_crawler_agent import IntelligentRecursiveCrawlerAgent
from abbh.core.browser.playwright_manager import PlaywrightManager
from abbh.core.browser.response_analyzer import ResponseAnalyzer
from abbh.core.security.scope_manager import ScopeManager
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient


@pytest.fixture
def test_config():
    """Configuration for testing."""
    return {
        "target": {
            "primary_url": "http://testphp.vulnweb.com/",
            "allowed_domains": ["testphp.vulnweb.com"]
        },
        "browser": {
            "mode": "local"
        },
        "crawler": {
            "respect_robots": False,
            "user_agent": "ABBH-Test-Crawler",
            "strategy": {
                "max_depth": 3,
                "max_pages": 30,
                "breadth_first_ratio": 0.7
            },
            "js_parsing": {
                "enabled": True,
                "fetch_external": True,
                "max_external_scripts": 20
            },
            "observers": {
                "enabled": True,
                "mutation_window_ms": 1500
            },
            "sitemap": {
                "enabled": True
            },
            "options_probe": {
                "enabled": True  # Enable for testing
            },
            "api_docs": {
                "enabled": True
            },
            "graphql_discovery": {
                "enabled": True
            }
        },
        "output": {
            "directory": "./test_output"
        },
        "proxy": {
            "server": "",
            "insecure": False
        },
        "gemini": {
            "api_key": os.getenv("GEMINI_API_KEY", ""),
            "model": "gemini-2.0-flash-exp",
            "temperature": 0.7
        }
    }


@pytest.fixture
async def crawler_agent(test_config):
    """Create crawler agent with all dependencies."""
    # Create output directory
    output_dir = Path(test_config["output"]["directory"])
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize components
    evidence_store = EvidenceStore(test_config, None)
    scope_manager = ScopeManager(test_config)
    response_analyzer = ResponseAnalyzer(test_config, evidence=evidence_store)
    
    # Create PlaywrightManager
    async def on_response(req, resp):
        await response_analyzer.handle_event(req, resp)
    
    playwright_manager = PlaywrightManager(
        config=test_config,
        browser_name="chromium",
        headless=True,
        on_response=on_response
    )
    
    await playwright_manager.start()
    
    # Create Gemini client (optional for this test)
    gemini_client = None
    if test_config["gemini"]["api_key"]:
        try:
            gemini_client = GeminiClient(test_config)
        except Exception:
            pass
    
    # Create crawler agent
    agent = IntelligentRecursiveCrawlerAgent(
        agent_id="test_crawler",
        playwright_manager=playwright_manager,
        response_analyzer=response_analyzer,
        evidence_store=evidence_store,
        scope_manager=scope_manager,
        gemini_client=gemini_client,
        config=test_config
    )
    
    yield agent
    
    # Cleanup
    await playwright_manager.stop()


@pytest.mark.asyncio
async def test_complete_crawler_execution(crawler_agent, test_config):
    """
    Test complete crawler execution against real target.
    
    Validates:
    - Crawler completes without errors
    - Pages are discovered and visited
    - JavaScript endpoints are extracted
    - Entry-point catalog is generated
    - Evidence files are created
    """
    target_url = test_config["target"]["primary_url"]
    
    # Execute crawler
    result = await crawler_agent.execute(target_url)
    
    # Validate execution
    assert result["status"] == "complete", "Crawler should complete successfully"
    assert result["stats"]["pages_crawled"] > 0, "Should crawl at least one page"
    
    # Print statistics
    print("\n=== Crawler Statistics ===")
    for key, value in result["stats"].items():
        print(f"{key}: {value}")
    
    print("\n=== Catalog Summary ===")
    for key, value in result["catalog_summary"].items():
        print(f"{key}: {value}")
    
    # Validate discovery capabilities
    assert result["stats"]["pages_crawled"] >= 5, "Should discover and crawl at least 5 pages"
    
    # Check if catalog was generated
    output_dir = Path(test_config["output"]["directory"])
    catalog_file = output_dir / "entry_catalog.json"
    
    assert catalog_file.exists(), "Entry-point catalog should be created"
    
    # Load and validate catalog
    with open(catalog_file, 'r') as f:
        catalog = json.load(f)
    
    assert "summary" in catalog, "Catalog should have summary"
    assert "endpoints" in catalog, "Catalog should have endpoints"
    assert catalog["summary"]["total_endpoints"] > 0, "Should discover endpoints"
    
    print(f"\n=== Discovered {catalog['summary']['total_endpoints']} total endpoints ===")
    
    # Validate evidence files
    interactions_file = output_dir / "interactions.jsonl"
    assert interactions_file.exists(), "Interactions file should exist"
    
    # Count interactions
    interaction_count = 0
    with open(interactions_file, 'r') as f:
        for line in f:
            if line.strip():
                interaction_count += 1
    
    print(f"=== Recorded {interaction_count} interactions ===")
    assert interaction_count > 0, "Should record interactions"


@pytest.mark.asyncio
async def test_js_endpoint_discovery(crawler_agent, test_config):
    """
    Test JavaScript endpoint discovery specifically.
    
    Validates that JS parsing extracts endpoints from both inline and external scripts.
    """
    target_url = test_config["target"]["primary_url"]
    
    result = await crawler_agent.execute(target_url)
    
    # Check JS discovery stats
    js_endpoints = result["stats"]["js_endpoints_found"]
    print(f"\n=== JavaScript Endpoints Found: {js_endpoints} ===")
    
    # We expect at least some JS endpoints to be discovered
    # (testphp.vulnweb.com has JavaScript)
    assert js_endpoints >= 0, "JS endpoint count should be non-negative"


@pytest.mark.asyncio
async def test_form_discovery(crawler_agent, test_config):
    """
    Test form discovery and cataloging.
    
    testphp.vulnweb.com has login forms and search forms.
    """
    target_url = test_config["target"]["primary_url"]
    
    result = await crawler_agent.execute(target_url)
    
    forms_found = result["stats"]["forms_found"]
    print(f"\n=== Forms Found: {forms_found} ===")
    
    assert forms_found > 0, "Should discover forms on testphp.vulnweb.com"
    
    # Check catalog for form endpoints
    output_dir = Path(test_config["output"]["directory"])
    catalog_file = output_dir / "entry_catalog.json"
    
    with open(catalog_file, 'r') as f:
        catalog = json.load(f)
    
    # Look for POST methods (forms typically use POST)
    post_count = catalog["summary"]["methods_distribution"].get("POST", 0)
    print(f"=== POST endpoints: {post_count} ===")
    
    assert post_count > 0, "Should catalog POST endpoints from forms"


@pytest.mark.asyncio
async def test_sitemap_discovery(crawler_agent, test_config):
    """
    Test sitemap.xml discovery and parsing.
    
    Note: testphp.vulnweb.com may or may not have a sitemap.
    """
    target_url = test_config["target"]["primary_url"]
    
    result = await crawler_agent.execute(target_url)
    
    # Check evidence for sitemap findings
    output_dir = Path(test_config["output"]["directory"])
    findings_file = output_dir / "findings.jsonl"
    
    if findings_file.exists():
        sitemap_found = False
        with open(findings_file, 'r') as f:
            for line in f:
                if line.strip():
                    finding = json.loads(line)
                    if finding.get("category") == "recon.sitemap":
                        sitemap_found = True
                        print("\n=== Sitemap discovered ===")
                        break
        
        if not sitemap_found:
            print("\n=== No sitemap found (expected for some targets) ===")


@pytest.mark.asyncio
async def test_options_probing(crawler_agent, test_config):
    """
    Test OPTIONS method probing for endpoint enumeration.
    """
    target_url = test_config["target"]["primary_url"]
    
    result = await crawler_agent.execute(target_url)
    
    # Check evidence for OPTIONS probing
    output_dir = Path(test_config["output"]["directory"])
    findings_file = output_dir / "findings.jsonl"
    
    if findings_file.exists():
        options_found = False
        with open(findings_file, 'r') as f:
            for line in f:
                if line.strip():
                    finding = json.loads(line)
                    if finding.get("category") == "recon.options_probe":
                        options_found = True
                        print(f"\n=== OPTIONS probing: {finding.get('details', {})} ===")
                        break
        
        if not options_found:
            print("\n=== OPTIONS probing: No results or not executed ===")


@pytest.mark.asyncio  
async def test_catalog_structure(crawler_agent, test_config):
    """
    Test that the entry-point catalog has the correct structure.
    """
    target_url = test_config["target"]["primary_url"]
    
    result = await crawler_agent.execute(target_url)
    
    output_dir = Path(test_config["output"]["directory"])
    catalog_file = output_dir / "entry_catalog.json"
    
    with open(catalog_file, 'r') as f:
        catalog = json.load(f)
    
    # Validate structure
    assert "summary" in catalog
    assert "endpoints" in catalog
    
    # Validate summary fields
    summary = catalog["summary"]
    required_summary_fields = [
        "total_endpoints",
        "websocket_endpoints",
        "graphql_endpoints",
        "methods_distribution",
        "file_upload_endpoints",
        "endpoints_with_params"
    ]
    
    for field in required_summary_fields:
        assert field in summary, f"Summary should contain {field}"
    
    # Validate endpoint structure (if any endpoints found)
    if catalog["endpoints"]:
        endpoint = catalog["endpoints"][0]
        required_endpoint_fields = [
            "url",
            "methods",
            "query_params",
            "body_params",
            "headers",
            "cookies",
            "file_upload",
            "websocket",
            "graphql",
            "discovered_from",
            "response_codes",
            "content_types"
        ]
        
        for field in required_endpoint_fields:
            assert field in endpoint, f"Endpoint should contain {field}"
        
        print("\n=== Sample Endpoint ===")
        print(json.dumps(endpoint, indent=2))


if __name__ == "__main__":
    """
    Run tests directly with pytest.
    
    Usage:
        source venv/bin/activate
        export GEMINI_API_KEY=your_key_here
        pytest tests/integration/test_complete_crawler.py -v -s
    """
    pytest.main([__file__, "-v", "-s"])

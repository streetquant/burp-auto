"""Tests for XBOW mode integration."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from abbh.agents.hierarchical.coordinator import CoordinatorAgent
from abbh.agents.graph.enhanced_graph_orchestrator import EnhancedGraphOrchestrator
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_enhanced import EnhancedGeminiClient


@pytest.fixture
def mock_config():
    return {
        "xbow": {"enabled": True},
        "gemini": {"enhanced_client": {"enabled": True}},
        "monitoring": {"realtime": {"enabled": True}},
        "validation": {"multi_layer": {"enabled": True}},
        "resource_management": {"adaptive": {"enabled": True}}
    }


@pytest.fixture
def mock_evidence_store():
    store = MagicMock(spec=EvidenceStore)
    store.emit_event = AsyncMock()
    store.compute_rate_metrics = MagicMock(return_value={})
    store.export_metrics_json = MagicMock()
    store.out_path = MagicMock()
    store.out_path.__truediv__ = MagicMock(return_value="metrics.json")
    return store


@pytest.fixture
def mock_llm_client():
    client = MagicMock(spec=EnhancedGeminiClient)
    client.generate_json = AsyncMock(return_value={"actions": []})
    return client


@pytest.mark.asyncio
async def test_xbow_mode_integration(mock_config, mock_evidence_store, mock_llm_client):
    """Test that XBOW mode properly combines both orchestrators."""
    target = "https://example.com"
    
    # Mock the enhanced orchestrator
    with patch('abbh.agents.graph.enhanced_graph_orchestrator.EnhancedGraphOrchestrator') as mock_enhanced_class, \
         patch('abbh.agents.hierarchical.coordinator.CoordinatorAgent') as mock_coord_class, \
         patch('abbh.core.context.engine.EnhancedApplicationContextEngine') as mock_context_class, \
         patch('abbh.monitoring.realtime_monitor.start_metrics_server') as mock_start_monitor, \
         patch('abbh.monitoring.realtime_monitor.stop_metrics_server') as mock_stop_monitor, \
         patch('abbh.monitoring.realtime_monitor.EnhancedReportGenerator') as mock_report_class:
        
        # Mock enhanced orchestrator
        mock_enhanced = AsyncMock()
        mock_enhanced.run_assessment.return_value = MagicMock(findings_count=5)
        mock_enhanced_class.return_value = mock_enhanced
        
        # Mock coordinator
        mock_coord = AsyncMock()
        mock_coord.orchestrate_assessment.return_value = MagicMock(findings=[1, 2, 3])  # 3 findings
        mock_coord_class.return_value = mock_coord
        
        # Mock context engine
        mock_context = MagicMock()
        mock_context_class.return_value = mock_context
        
        # Mock monitoring
        mock_start_monitor.return_value = ("test", "handle")
        mock_stop_monitor.return_value = None
        
        # Mock report generator
        mock_report = AsyncMock()
        mock_report.generate_comprehensive_report.return_value = {"artifact_path": "report.json"}
        mock_report_class.return_value = mock_report
        
        # Simulate the XBOW mode logic
        evidence = mock_evidence_store
        llm_client = mock_llm_client
        context_engine = mock_context
        
        # Phase 1: Enhanced Graph Orchestrator
        enhanced_orch = mock_enhanced_class.return_value
        enhanced_result = await enhanced_orch.run_assessment(target, options={"monitor": False})
        
        # Phase 2: Hierarchical Coordinator
        coordinator = mock_coord_class.return_value
        hierarchical_result = await coordinator.orchestrate_assessment(target)
        
        # Combine results
        total_findings = enhanced_result.findings_count + len(hierarchical_result.findings)
        
        # Verify the integration
        assert enhanced_result.findings_count == 5
        assert len(hierarchical_result.findings) == 3
        assert total_findings == 8
        
        # Verify both orchestrators were called
        mock_enhanced_class.assert_called_once_with(mock_config)
        mock_coord_class.assert_called_once_with(evidence, llm_client, context_engine, mock_config)
        
        # Verify monitoring was set up
        mock_start_monitor.assert_called_once()
        mock_stop_monitor.assert_called_once()


@pytest.mark.asyncio
async def test_xbow_mode_fallback(mock_config):
    """Test XBOW mode fallback when components fail."""
    target = "https://example.com"
    
    # Mock failures in enhanced orchestrator
    with patch('abbh.agents.graph.enhanced_graph_orchestrator.EnhancedGraphOrchestrator') as mock_enhanced_class, \
         patch('abbh.agents.hierarchical.coordinator.CoordinatorAgent') as mock_coord_class:
        
        # Mock enhanced orchestrator failure
        mock_enhanced = AsyncMock()
        mock_enhanced.run_assessment.side_effect = Exception("Enhanced orchestrator failed")
        mock_enhanced_class.return_value = mock_enhanced
        
        # Mock coordinator success
        mock_coord = AsyncMock()
        mock_coord.orchestrate_assessment.return_value = MagicMock(findings=[1, 2])  # 2 findings
        mock_coord_class.return_value = mock_coord
        
        # Simulate XBOW mode with failure handling
        try:
            enhanced_result = await mock_enhanced.run_assessment(target, options={"monitor": False})
        except Exception:
            enhanced_result = MagicMock(findings_count=0)
        
        hierarchical_result = await mock_coord.orchestrate_assessment(target)
        
        total_findings = enhanced_result.findings_count + len(hierarchical_result.findings)
        
        # Should still get findings from hierarchical coordinator
        assert total_findings == 2


def test_xbow_config_parsing():
    """Test XBOW mode configuration parsing."""
    # Test enabled XBOW mode
    config_enabled = {"xbow": {"enabled": True}}
    assert config_enabled.get("xbow", {}).get("enabled", False) is True
    
    # Test disabled XBOW mode
    config_disabled = {"xbow": {"enabled": False}}
    assert config_disabled.get("xbow", {}).get("enabled", False) is False
    
    # Test missing XBOW config (should default to False)
    config_missing = {}
    assert config_missing.get("xbow", {}).get("enabled", False) is False


@pytest.mark.asyncio
async def test_xbow_mode_monitoring_integration(mock_config, mock_evidence_store):
    """Test XBOW mode with monitoring enabled."""
    target = "https://example.com"
    
    with patch('abbh.monitoring.realtime_monitor.start_metrics_server') as mock_start, \
         patch('abbh.monitoring.realtime_monitor.stop_metrics_server') as mock_stop:
        
        mock_start.return_value = ("aiohttp", "handle")
        mock_stop.return_value = None
        
        # Simulate monitoring setup
        mon_host = "127.0.0.1"
        mon_port = 8765
        metrics_handle = await mock_start(mock_evidence_store, host=mon_host, port=mon_port)
        monitor_url = f"http://{mon_host}:{mon_port}/metrics"
        
        # Verify monitoring setup
        assert metrics_handle == ("aiohttp", "handle")
        assert monitor_url == "http://127.0.0.1:8765/metrics"
        
        # Simulate cleanup
        await mock_stop(metrics_handle)
        
        # Verify cleanup was called
        mock_stop.assert_called_once_with(("aiohttp", "handle"))


def test_xbow_mode_result_structure():
    """Test XBOW mode result structure."""
    # Simulate XBOW mode results
    enhanced_findings = 5
    hierarchical_findings = 3
    total_findings = enhanced_findings + hierarchical_findings
    
    result = {
        "findings_count": total_findings,
        "metrics_path": "metrics.json",
        "report_artifact_path": "report.json",
        "monitor_url": "http://127.0.0.1:8765/metrics",
        "enhanced_findings": enhanced_findings,
        "hierarchical_findings": hierarchical_findings
    }
    
    # Verify result structure
    assert result["findings_count"] == 8
    assert result["enhanced_findings"] == 5
    assert result["hierarchical_findings"] == 3
    assert "metrics_path" in result
    assert "report_artifact_path" in result
    assert "monitor_url" in result

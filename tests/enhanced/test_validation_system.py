"""Tests for the multi-layer validation system."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from abbh.agents.hierarchical.validation import ValidationAgent
from abbh.core.storage.evidence_store import EvidenceStore
from abbh.integrations.llm.gemini_client import GeminiClient


@pytest.fixture
def mock_config():
    return {
        "validation": {
            "multi_layer": {
                "enabled": True,
                "consensus_threshold": 0.7
            }
        }
    }


@pytest.fixture
def mock_evidence_store():
    return MagicMock(spec=EvidenceStore)


@pytest.fixture
def mock_llm_client():
    client = MagicMock(spec=GeminiClient)
    client.generate_json = AsyncMock(return_value={
        "valid": True,
        "confidence": 0.8,
        "rationale": "SQL error pattern detected"
    })
    return client


@pytest.fixture
def validation_agent(mock_config, mock_evidence_store, mock_llm_client):
    return ValidationAgent(
        evidence_store=mock_evidence_store,
        llm_client=mock_llm_client,
        config=mock_config
    )


@pytest.mark.asyncio
async def test_validate_finding_sqli(validation_agent):
    """Test SQL injection finding validation."""
    evidence = {
        "error_pattern": "MySQL syntax error",
        "response_time": 0.5
    }
    
    with patch('abbh.agents.hierarchical.validation.MultiLayerValidationSystem') as mock_mlv_class:
        mock_mlv = AsyncMock()
        mock_mlv.validate.return_value = MagicMock(valid=True, confidence=0.8)
        mock_mlv_class.return_value = mock_mlv
        
        result = await validation_agent.validate_finding("injection.sql", evidence)
        
        assert result.valid is True
        assert result.confidence == 0.8


@pytest.mark.asyncio
async def test_validate_finding_xss(validation_agent):
    """Test XSS finding validation."""
    evidence = {
        "reflection": True,
        "payload": "<script>alert(1)</script>"
    }
    
    with patch('abbh.agents.hierarchical.validation.MultiLayerValidationSystem') as mock_mlv_class:
        mock_mlv = AsyncMock()
        mock_mlv.validate.return_value = MagicMock(valid=True, confidence=0.7)
        mock_mlv_class.return_value = mock_mlv
        
        result = await validation_agent.validate_finding("client.xss", evidence)
        
        assert result.valid is True
        assert result.confidence == 0.7


@pytest.mark.asyncio
async def test_validate_finding_business_logic(validation_agent):
    """Test business logic finding validation."""
    evidence = {
        "risk_cues": ["missing_csrf", "weak_auth"]
    }
    
    result = await validation_agent.validate_finding("business.logic", evidence)
    
    # Business logic should be treated as low-confidence valid
    assert result.valid is True
    assert result.confidence == 0.4


@pytest.mark.asyncio
async def test_validate_finding_fallback(validation_agent):
    """Test validation fallback for unknown vulnerability types."""
    evidence = {"some": "data"}
    
    result = await validation_agent.validate_finding("unknown_vuln", evidence)
    
    # Should fall back to conservative validation
    assert result.valid is False
    assert result.confidence == 0.3


@pytest.mark.asyncio
async def test_generate_proof_of_concept_enabled(validation_agent):
    """Test PoC generation when enabled."""
    vuln_type = "injection.sql"
    evidence = {"error_pattern": "MySQL syntax error"}
    
    with patch('abbh.agents.hierarchical.validation.ProofOfConceptGenerator') as mock_poc_class:
        mock_poc = AsyncMock()
        mock_poc.generate_poc.return_value = MagicMock(
            title="SQL Injection PoC",
            steps=["1. Send baseline request", "2. Inject payload", "3. Observe error"],
            success_criteria=["SQL error in response"]
        )
        mock_poc_class.return_value = mock_poc
        
        poc = await validation_agent.generate_proof_of_concept(vuln_type, evidence)
        
        assert poc["type"] == vuln_type
        assert "steps" in poc
        assert "title" in poc
        assert "success_criteria" in poc


@pytest.mark.asyncio
async def test_generate_proof_of_concept_disabled(validation_agent):
    """Test PoC generation fallback when disabled."""
    # Disable PoC generation
    validation_agent.config["validation"]["multi_layer"]["proof_of_concept"] = False
    
    vuln_type = "injection.sql"
    evidence = {"error_pattern": "MySQL syntax error"}
    
    poc = await validation_agent.generate_proof_of_concept(vuln_type, evidence)
    
    # Should return fallback stub
    assert poc["type"] == vuln_type
    assert "steps" in poc
    assert "evidence_keys" in poc
    assert len(poc["steps"]) == 3  # Default 3 steps


@pytest.mark.asyncio
async def test_validation_agent_mlv_disabled(validation_agent):
    """Test validation when multi-layer validation is disabled."""
    # Disable multi-layer validation
    validation_agent._mlv_enabled = False
    
    evidence = {"error_pattern": "MySQL syntax error"}
    
    with patch('abbh.agents.hierarchical.validation.SimpleValidators') as mock_simple_class:
        mock_simple = AsyncMock()
        mock_simple.validate_sqli.return_value = MagicMock(valid=True, confidence=0.6)
        mock_simple_class.return_value = mock_simple
        
        result = await validation_agent.validate_finding("injection.sql", evidence)
        
        # Should use simple validators
        assert result.valid is True
        assert result.confidence == 0.6


def test_validation_agent_initialization(mock_config, mock_evidence_store, mock_llm_client):
    """Test validation agent initialization."""
    agent = ValidationAgent(mock_evidence_store, mock_llm_client, mock_config)
    
    assert agent.evidence_store == mock_evidence_store
    assert agent.llm_client == mock_llm_client
    assert agent.config == mock_config
    assert agent._mlv_enabled is True  # Should be enabled by default


def test_validation_agent_mlv_disabled_config(mock_evidence_store, mock_llm_client):
    """Test validation agent with MLV disabled in config."""
    config = {
        "validation": {
            "multi_layer": {"enabled": False}
        }
    }
    
    agent = ValidationAgent(mock_evidence_store, mock_llm_client, config)
    
    assert agent._mlv_enabled is False


def test_validation_agent_invalid_config(mock_evidence_store, mock_llm_client):
    """Test validation agent with invalid config."""
    config = {}  # No validation section
    
    agent = ValidationAgent(mock_evidence_store, mock_llm_client, config)
    
    # Should default to enabled
    assert agent._mlv_enabled is True

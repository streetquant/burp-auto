"""Tests for the enhanced Gemini client."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from abbh.integrations.llm.gemini_enhanced import EnhancedGeminiClient


@pytest.fixture
def mock_config():
    return {
        "gemini": {
            "api_key": "test_key",
            "model": "gemini-pro"
        }
    }


@pytest.fixture
def enhanced_client(mock_config):
    return EnhancedGeminiClient(mock_config)


def test_enhanced_client_initialization_with_config(mock_config):
    """Test client initialization with config dict."""
    client = EnhancedGeminiClient(mock_config)
    assert client.config == mock_config


def test_enhanced_client_initialization_with_api_key():
    """Test client initialization with API key string."""
    client = EnhancedGeminiClient("test_api_key")
    assert client.config["gemini"]["api_key"] == "test_api_key"


def test_enhanced_client_initialization_with_model():
    """Test client initialization with model override."""
    client = EnhancedGeminiClient("test_key", model="gemini-2.5-flash")
    assert client.config["gemini"]["model"] == "gemini-2.5-flash"


def test_as_json_valid_json():
    """Test JSON parsing with valid JSON."""
    client = EnhancedGeminiClient({})
    result = client._as_json('{"key": "value"}')
    assert result == {"key": "value"}


def test_as_json_with_code_fences():
    """Test JSON parsing with code fences."""
    client = EnhancedGeminiClient({})
    result = client._as_json('```json\n{"key": "value"}\n```')
    assert result == {"key": "value"}


def test_as_json_invalid_json():
    """Test JSON parsing with invalid JSON."""
    client = EnhancedGeminiClient({})
    result = client._as_json("not json")
    assert result == {"raw": "not json"}


def test_array_of_strings_valid():
    """Test array extraction with valid string array."""
    client = EnhancedGeminiClient({})
    data = {"items": ["a", "b", "c"]}
    result = client._array_of_strings(data, "items")
    assert result == ["a", "b", "c"]


def test_array_of_strings_invalid():
    """Test array extraction with invalid data."""
    client = EnhancedGeminiClient({})
    data = {"items": [1, 2, 3]}  # Not strings
    result = client._array_of_strings(data, "items")
    assert result == []


@pytest.mark.asyncio
async def test_maybe_generate_with_patched_generate(enhanced_client):
    """Test generation with patched generate method."""
    # Patch the generate method to return a coroutine
    async def mock_generate(prompt, system_instruction=None, temperature=0.2):
        return "Generated text"
    
    enhanced_client.generate = mock_generate
    
    result = await enhanced_client._maybe_generate("test prompt")
    assert result == "Generated text"


@pytest.mark.asyncio
async def test_retry_generate_json_success(enhanced_client):
    """Test successful JSON generation with retries."""
    mock_response = {"key": "value"}
    
    with patch.object(enhanced_client, 'generate_json', new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = mock_response
        
        result = await enhanced_client._retry_generate_json({"test": "data"})
        
        assert result == mock_response
        mock_generate.assert_called_once()


@pytest.mark.asyncio
async def test_retry_generate_json_failure(enhanced_client):
    """Test JSON generation with retry failures."""
    with patch.object(enhanced_client, 'generate_json', new_callable=AsyncMock) as mock_generate:
        mock_generate.side_effect = Exception("API error")
        
        result = await enhanced_client._retry_generate_json({"test": "data"})
        
        # Should return empty dict after retries
        assert result == {}


@pytest.mark.asyncio
async def test_strategic_planning(enhanced_client):
    """Test strategic planning method."""
    context = {
        "target": "https://example.com",
        "endpoints": ["https://example.com/api"],
        "tech_stack": ["json_api"]
    }
    previous_findings = [{"type": "sqli", "severity": "high"}]
    
    mock_response = {
        "actions": [
            {
                "tool": "sqli",
                "priority": 0.8,
                "target": "https://example.com/api",
                "rationale": "High priority SQLi test"
            }
        ],
        "rationale": "Strategic plan"
    }
    
    with patch.object(enhanced_client, '_retry_generate_json', new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = mock_response
        
        result = await enhanced_client.strategic_planning(context, previous_findings)
        
        assert "actions" in result
        assert "rationale" in result
        assert len(result["actions"]) == 1
        assert result["actions"][0]["tool"] == "sqli"


@pytest.mark.asyncio
async def test_generate_contextual_payload(enhanced_client):
    """Test contextual payload generation."""
    vuln_type = "sqli"
    endpoint_context = {
        "url": "https://example.com/api",
        "parameters": ["id", "name"],
        "method": "GET",
        "technology_hints": ["mysql"]
    }
    previous_attempts = ["' OR 1=1--"]
    
    mock_response = [
        {"payload": "' UNION SELECT 1,2,3--", "technique": "union", "description": "Union-based injection"},
        {"payload": "' AND SLEEP(2)--", "technique": "time_based", "description": "Time-based blind injection"}
    ]
    
    with patch.object(enhanced_client, '_retry_generate_json', new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = mock_response
        
        result = await enhanced_client.generate_contextual_payload(vuln_type, endpoint_context, previous_attempts)
        
        assert len(result) == 2
        assert hasattr(result[0], "payload")
        assert hasattr(result[0], "technique")
        assert result[0].payload == "' UNION SELECT 1,2,3--"


@pytest.mark.asyncio
async def test_analyze_response_for_vulnerability(enhanced_client):
    """Test response analysis for vulnerability detection."""
    request = {"url": "https://example.com/api", "method": "GET", "params": {"id": "1'"}}
    response = {"status": 500, "text": "MySQL syntax error"}
    baseline = {"status": 200, "text": "Success"}
    vuln_type = "sqli"
    
    mock_response = {
        "valid": True,
        "confidence": 0.8,
        "indicators": ["SQL error", "500 status"],
        "rationale": "SQL syntax error indicates injection"
    }
    
    with patch.object(enhanced_client, '_retry_generate_json', new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = mock_response
        
        result = await enhanced_client.analyze_response_for_vulnerability(request, response, baseline, vuln_type)
        
        assert result["valid"] is True
        assert result["confidence"] == 0.8
        assert "SQL error" in result["indicators"]


@pytest.mark.asyncio
async def test_validate_finding(enhanced_client):
    """Test finding validation."""
    finding = {
        "type": "sqli",
        "endpoint": "https://example.com/api",
        "evidence": {"error_pattern": "MySQL syntax error"}
    }
    validation_evidence = {"response_time": 0.5}
    
    mock_response = {
        "valid": True,
        "confidence": 0.7,
        "rationale": "SQL error pattern confirms injection"
    }
    
    with patch.object(enhanced_client, '_retry_generate_json', new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = mock_response
        
        result = await enhanced_client.validate_finding(finding, validation_evidence)
        
        assert result["valid"] is True
        assert result["confidence"] == 0.7
        assert "SQL error" in result["rationale"]


def test_payload_item_dataclass():
    """Test PayloadItem dataclass."""
    from abbh.integrations.llm.gemini_enhanced import EnhancedGeminiClient
    
    item = EnhancedGeminiClient.PayloadItem(
        payload="' OR 1=1--",
        technique="boolean_based",
        description="Boolean-based blind injection",
        expected_indicator="Different response"
    )
    
    assert item.payload == "' OR 1=1--"
    assert item.technique == "boolean_based"
    assert item.description == "Boolean-based blind injection"
    assert item.expected_indicator == "Different response"

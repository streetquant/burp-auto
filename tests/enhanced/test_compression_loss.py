import pytest
from unittest.mock import Mock, patch
from abbh.core.memory.pmt import PmtNode, NodeType
from abbh.core.memory.intent_oriented_compressor import IntentOrientedCompressor, CompressionResult

@pytest.fixture
def sample_branch():
    # Create sample nodes
    nodes = [
        PmtNode(label="Planning recon on endpoint", node_type=NodeType.INTENT, data={"url": "http://test.com", "step": "map endpoints"}),
        PmtNode(label="Exploit attempt SQLi", node_type=NodeType.VULNERABILITY, data={"payload": "1' OR '1'='1", "response": "error leaked"}),
        PmtNode(label="Validation step", node_type=NodeType.STATE, data={"confirmed": True, "loss": "low"})
    ]
    return nodes

@pytest.fixture
def compressor():
    config = {"gemini": {"api_key": "dummy"}}
    compressor = IntentOrientedCompressor(config)
    # Mock Gemini for deterministic tests
    mock_gemini = Mock()
    mock_gemini.generate_content.return_value = "planning"  # Default intent
    compressor.gemini = mock_gemini
    # Mock for summaries
    mock_summary = Mock()
    mock_summary.return_value = "Mock summary for testing"
    with patch.object(compressor, 'get_llm_summary', mock_summary):
        yield compressor

def test_normalize_text(compressor):
    text = r"Escaped \x41 <script>alert(1)</script> &amp; entity"
    normalized = compressor.normalize_text(text)
    assert "Escaped" in normalized
    assert "<script>" not in normalized
    assert "&" not in normalized
    assert normalized.strip()  # Not empty

def test_classify_intent(compressor, sample_branch):
    intent = compressor.classify_intent(sample_branch)
    assert intent == "planning"  # From mock

    # Test fallback
    compressor.gemini = None
    fallback_intent = compressor.classify_intent(sample_branch)
    assert fallback_intent == "analysis"

def test_compress_levels(compressor, sample_branch):
    # Abstract
    result_abstract = compressor.compress(sample_branch, level='abstract')
    assert isinstance(result_abstract, CompressionResult)
    assert result_abstract.intent == "planning"
    assert "Mock summary" in result_abstract.abstract
    assert len(result_abstract.normalized_branch) == 3
    # Check normalization in branch (payload preserved, no escapes removed since none present)
    assert "1' OR '1'='1" in result_abstract.normalized_branch[1]['data']['payload']  # Preserved as is

    # Coarse
    result_coarse = compressor.compress(sample_branch, level='coarse')
    assert "Mock summary" in result_coarse.coarse_grained

    # Fine
    result_fine = compressor.compress(sample_branch, level='fine')
    full_text = ' '.join([n.label + ' ' + str(n.data) for n in sample_branch])
    assert len(result_fine.fine_grained) <= len(full_text) + 100  # Truncated

    # Loss check: compression reduces size
    original_size = len(full_text)
    compressed_size = len(result_coarse.coarse_grained)
    assert compressed_size < original_size * 0.8  # 20% reduction approx

def test_empty_branch(compressor):
    result = compressor.compress([])
    assert result.intent == "none"
    assert result.abstract == ""
    assert len(result.normalized_branch) == 0

# Note: No real similarity loss without embeddings; simple size-based "loss" used.
# For full loss, integrate with sentence-transformers if added to deps.
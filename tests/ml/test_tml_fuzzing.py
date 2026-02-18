"""Tests for Traditional ML fuzzing components."""
import pytest
import numpy as np

from abbh.ml.tml.advanced_tml_fuzzing import (
    AdvancedTMLFuzzing,
    PayloadFeatureExtractor,
    TMLFuzzingMetrics,
)


class TestPayloadFeatureExtractor:
    """Test payload feature extraction."""
    
    def test_initialization(self):
        """Test extractor initialization."""
        extractor = PayloadFeatureExtractor()
        
        assert len(extractor.feature_names) > 0
        assert 'length' in extractor.feature_names
        assert 'entropy' in extractor.feature_names
    
    def test_extract_basic_features(self):
        """Test extracting features from simple payload."""
        extractor = PayloadFeatureExtractor()
        
        payload = "test123"
        features = extractor.extract(payload)
        
        assert isinstance(features, np.ndarray)
        assert len(features) == len(extractor.feature_names)
        assert features[0] == len(payload)  # First feature is length
    
    def test_extract_sql_injection_features(self):
        """Test SQL injection pattern detection."""
        extractor = PayloadFeatureExtractor()
        
        payload = "' OR '1'='1' --"
        features = extractor.extract(payload)
        
        # Check SQL keyword detection (index 5 in feature vector)
        assert features[5] == 1  # has_sql_keywords
    
    def test_extract_xss_features(self):
        """Test XSS pattern detection."""
        extractor = PayloadFeatureExtractor()
        
        payload = "<script>alert(1)</script>"
        features = extractor.extract(payload)
        
        # Check XSS pattern detection (index 6)
        assert features[6] == 1  # has_xss_patterns
    
    def test_entropy_calculation(self):
        """Test entropy calculation."""
        extractor = PayloadFeatureExtractor()
        
        # Low entropy string
        low_entropy = "aaaaaaaaaa"
        low_features = extractor.extract(low_entropy)
        
        # High entropy string
        high_entropy = "a1B@c#D$e%"
        high_features = extractor.extract(high_entropy)
        
        # Index 4 is entropy
        assert high_features[4] > low_features[4]


class TestAdvancedTMLFuzzing:
    """Test TML fuzzing system."""
    
    @pytest.fixture
    def config(self):
        """Create test configuration."""
        return {
            'tml_fuzzing': {
                'n_estimators': 10,
                'max_depth': 5,
                'train_ratio': 0.8,
            },
        }
    
    def test_initialization(self, config):
        """Test TML fuzzer initialization."""
        fuzzer = AdvancedTMLFuzzing(config)
        
        assert fuzzer.n_estimators == 10
        assert fuzzer.max_depth == 5
        assert fuzzer.is_trained == False
    
    @pytest.mark.asyncio
    async def test_training(self, config):
        """Test model training."""
        fuzzer = AdvancedTMLFuzzing(config)
        
        try:
            await fuzzer._train_models()
            
            assert fuzzer.is_trained == True
            assert fuzzer.crash_predictor is not None
            assert fuzzer.coverage_predictor is not None
        except ImportError:
            pytest.skip("sklearn not installed")
    
    def test_generate_candidate_payloads(self, config):
        """Test payload generation."""
        fuzzer = AdvancedTMLFuzzing(config)
        
        candidates = fuzzer._generate_candidate_payloads()
        
        assert len(candidates) > 0
        assert any('OR' in p for p in candidates)  # SQL injection
        assert any('<script>' in p for p in candidates)  # XSS


class TestTMLFuzzingMetrics:
    """Test TML metrics."""
    
    def test_metrics_initialization(self):
        """Test metrics initialization."""
        metrics = TMLFuzzingMetrics()
        
        assert metrics.total_predictions == 0
        assert metrics.crashes_found == 0
        assert metrics.accuracy == 0.0


@pytest.mark.integration
class TestTMLFuzzingIntegration:
    """Integration tests for TML fuzzing."""
    
    @pytest.mark.asyncio
    async def test_full_fuzzing_workflow(self):
        """Test complete fuzzing workflow."""
        config = {
            'tml_fuzzing': {
                'n_estimators': 10,
                'max_depth': 5,
            },
        }
        
        fuzzer = AdvancedTMLFuzzing(config)
        
        try:
            await fuzzer.run({'target_url': 'http://test.com'})
            
            # Verify models were trained
            assert fuzzer.is_trained
            
            # Verify some predictions were made
            assert fuzzer.metrics.total_predictions > 0
        except ImportError:
            pytest.skip("sklearn not installed")

import pytest
import json
import pickle
from pathlib import Path
from unittest.mock import Mock, patch
import numpy as np

from abbh.analyzers.anomaly.ml_anomaly import MLAnomalyAnalyzer
from abbh.analyzers.anomaly.statistical import StatisticalAnomaly
from abbh.core.config import load_config

@pytest.fixture
def config_path():
    return "config/default.yaml"

@pytest.fixture
def mock_config(config_path):
    config = load_config(config_path)
    config.data["analyzers"] = config.data.get("analyzers", {})
    config.data["analyzers"]["ml_anomaly"] = {
        "enabled": True,
        "hmm_threshold": -10.0,
        "kmeans_threshold": 2.0
    }
    return config

@pytest.fixture
def mock_out_dir(tmp_path):
    d = tmp_path / "output"
    d.mkdir()
    (d / "findings.jsonl").write_text('{"url": "test", "status": 200}\n{"url": "test", "status": 404}\n')
    return str(d)

def test_ml_anomaly_analyzer_init(mock_config, tmp_path):
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml", model_path=str(tmp_path / "test.pkl"))
    assert analyzer.enabled is True  # Assuming deps are installed in test env
    assert analyzer.threshold_hmm == -10.0
    assert analyzer.fallback is None  # Since enabled

def test_fit_hmm_success(mock_config, mock_out_dir):
    with patch('abbh.analyzers.anomaly.ml_anomaly.build_endpoint_series') as mock_build:
        mock_build.return_value = {
            "/test": {"statuses": [200, 200, 404, 200]},
            "/api": {"statuses": [200, 500, 200]}
        }
        analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
        success = analyzer.fit(mock_out_dir)
        assert success is True
        assert analyzer.hmm_model is not None
        assert analyzer.kmeans_model is not None

def test_fit_hmm_empty_sequences(mock_config, mock_out_dir):
    with patch('abbh.analyzers.anomaly.ml_anomaly.build_endpoint_series') as mock_build:
        mock_build.return_value = {}
        analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
        success = analyzer.fit(mock_out_dir)
        assert success is False
        assert analyzer.hmm_model is None
        assert analyzer.kmeans_model is None

def test_score_sequence_anomaly(mock_config, mock_out_dir):
    # Pre-fit a model
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    with patch('abbh.analyzers.anomaly.ml_anomaly.hmm.GaussianHMM.score') as mock_score:
        mock_score.return_value = -15.0  # Anomalous logprob
        result = analyzer.score_sequence([200, 404, 500])
        assert result["anomaly"] is True
        assert result["score"] == -15.0
        assert result["threshold"] == -10.0

def test_score_sequence_normal(mock_config, mock_out_dir):
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    with patch('abbh.analyzers.anomaly.ml_anomaly.hmm.GaussianHMM.score') as mock_score:
        mock_score.return_value = -5.0  # Normal
        result = analyzer.score_sequence([200, 200, 200])
        assert result["anomaly"] is False
        assert result["score"] == -5.0

def test_score_sequence_fallback(mock_config, mock_out_dir):
    # Disable ML
    config = mock_config.copy()
    config["analyzers"]["ml_anomaly"]["enabled"] = False
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    assert analyzer.enabled is False
    assert analyzer.fallback is not None
    result = analyzer.score_sequence([200, 404])
    assert "outliers" in result
    assert result["available"] is False  # Fallback used

def test_score_sample_anomaly(mock_config, mock_out_dir):
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    with patch('abbh.analyzers.anomaly.ml_anomaly.KMeans.predict') as mock_predict:
        with patch('abbh.analyzers.anomaly.ml_anomaly.KMeans.cluster_centers_') as mock_centers:
            mock_centers.__getitem__.return_value = np.array([[0.0]])
            mock_predict.return_value = [0]
            # Mock distance calculation
            with patch('numpy.linalg.norm') as mock_norm:
                mock_norm.return_value = 3.0  # > threshold
                result = analyzer.score_sample(10.0)
                assert result["anomaly"] is True
                assert result["score"] == 3.0
                assert result["threshold"] == 2.0

def test_score_sample_normal(mock_config, mock_out_dir):
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    with patch('numpy.linalg.norm') as mock_norm:
        mock_norm.return_value = 1.0  # < threshold
        result = analyzer.score_sample(1.0)
        assert result["anomaly"] is False
        assert result["score"] == 1.0

def test_score_sample_fallback(mock_config, mock_out_dir):
    config = mock_config.copy()
    config["analyzers"]["ml_anomaly"]["enabled"] = False
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    result = analyzer.score_sample(100.0)
    assert "outliers" in result

def test_score_signal_sequence(mock_config, mock_out_dir):
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    signal = {"status_sequence": [200, 404, 500]}
    with patch('abbh.analyzers.anomaly.ml_anomaly.hmm.GaussianHMM.score') as mock_score:
        mock_score.return_value = -12.0
        result = analyzer.score_signal(signal)
        assert result["anomaly"] is True
        assert result["method"] == "hmm"

def test_score_signal_value(mock_config, mock_out_dir):
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    signal = {"body_length": 10000}
    with patch('numpy.linalg.norm') as mock_norm:
        mock_norm.return_value = 1.5  # < threshold
        result = analyzer.score_signal(signal)
        assert result["anomaly"] is False
        assert result["method"] == "kmeans"

def test_score_signal_fallback(mock_config, mock_out_dir):
    config = mock_config.copy()
    config["analyzers"]["ml_anomaly"]["enabled"] = False
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    signal = {"status": 404}
    result = analyzer.score_signal(signal)
    assert "outliers" in result

@pytest.mark.asyncio
async def test_integration_recon_signals(mock_out_dir, mock_config):
    # Simulate vulns.jsonl as signals
    vulns_path = Path("tests/data/vulns.jsonl")
    if not vulns_path.exists():
        # Create mock data
        vulns_path.parent.mkdir(parents=True, exist_ok=True)
        vulns_path.write_text('{"url": "http://test.com/api", "status_sequence": [200, 200, 500], "body_length": 100}\n{"url": "http://test.com/login", "status_sequence": [200, 404, 200], "body_length": 5000}\n')
    
    # Fit on mock dir
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml")
    analyzer.fit(mock_out_dir)
    
    # Load vulns as signals
    signals = []
    with open(vulns_path, "r") as f:
        for line in f:
            signals.append(json.loads(line))
    
    anomalies_detected = 0
    for sig in signals:
        result = analyzer.score_signal(sig)
        if result.get("anomaly", False):
            anomalies_detected += 1
    
    # Assert at least one anomaly detected (e.g., the 500 in sequence)
    assert anomalies_detected >= 1

def test_model_persistence(mock_config, tmp_path):
    model_path = tmp_path / "hmm.pkl"
    analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml", model_path=str(model_path))
    
    # Mock fit
    with patch('abbh.analyzers.anomaly.ml_anomaly.hmm.GaussianHMM.fit'):
        analyzer.hmm_model = Mock(spec=hmm.GaussianHMM)
        analyzer._save_model()
    
    # Load
    loaded_analyzer = MLAnomalyAnalyzer(config_path="config/default.yaml", model_path=str(model_path))
    assert loaded_analyzer.hmm_model is not None
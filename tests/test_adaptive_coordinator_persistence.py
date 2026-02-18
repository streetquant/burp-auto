"""Unit tests for adaptive coordinator persistence enhancements."""
import pytest
import json
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from abbh.mlops.adaptive_coordinator import AdaptiveCoordinator


class TestAdaptiveCoordinatorPersistence:
    """Test suite for per-target adaptation summaries."""

    @pytest.fixture
    def temp_output_dir(self):
        """Create temporary output directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    @pytest.fixture
    def mock_config(self, temp_output_dir):
        """Mock configuration with temporary output directory."""
        return {
            'output': {'directory': str(temp_output_dir)},
            'mlops': {'adaptive_coordinator': {}}
        }

    @pytest.fixture
    def coordinator(self, mock_config):
        """Create adaptive coordinator instance."""
        return AdaptiveCoordinator(mock_config)

    def test_persistence_directory_creation(self, coordinator, temp_output_dir):
        """Test that data lake directory is created on init."""
        expected_dir = temp_output_dir / 'data_lake' / 'adaptations'
        assert expected_dir.exists(), "Data lake adaptations directory should be created"

    @pytest.mark.asyncio
    async def test_adapt_to_feedback_persists_summary(self, coordinator, temp_output_dir):
        """Test that adaptation feedback is persisted to disk."""
        target_info = {
            'url': 'http://testphp.vulnweb.com',
            'technologies': ['PHP', 'Apache'],
            'complexity_score': 0.7,
            'security_score': 0.5
        }

        strategy = {
            'name': 'gradient_guided',
            'module': 'gradient_guided',
            'confidence': 0.8
        }

        result = {
            'success': True,
            'score': 0.9,
            'vulnerabilities_found': 2,
            'payloads_tested': 50,
            'coverage_gained': 0.15
        }

        # Execute adaptation
        await coordinator.adapt_to_feedback(target_info, strategy, result)

        # Verify file was created
        adaptations_dir = temp_output_dir / 'data_lake' / 'adaptations'
        adaptation_files = list(adaptations_dir.glob('*_adaptation.json'))
        assert len(adaptation_files) == 1, "Adaptation summary should be persisted"

        # Verify content
        with open(adaptation_files[0], 'r') as f:
            summary = json.load(f)

        assert summary['target']['url'] == 'http://testphp.vulnweb.com'
        assert summary['adaptations']['latest_strategy'] == 'gradient_guided'
        assert summary['adaptations']['latest_success'] is True
        assert summary['adaptations']['total_adaptations'] == 1
        assert 'adaptation_history' in summary
        assert len(summary['adaptation_history']) == 1

    @pytest.mark.asyncio
    async def test_multiple_adaptations_recorded(self, coordinator, temp_output_dir):
        """Test that multiple adaptations for same target are recorded."""
        target_info = {'url': 'http://example.com'}
        strategy = {'name': 'lstm_gan'}
        result = {'success': True, 'score': 0.8}

        # Multiple adaptations
        for i in range(5):
            result['score'] = 0.5 + (i * 0.1)
            await coordinator.adapt_to_feedback(target_info, strategy, result)

        # Retrieve summary
        summary = coordinator.get_target_adaptation_summary('http://example.com')

        assert summary is not None
        assert summary['adaptations']['total_adaptations'] == 5
        assert len(summary['adaptation_history']) == 5

    @pytest.mark.asyncio
    async def test_strategy_performance_tracking(self, coordinator):
        """Test that strategy performance is tracked correctly."""
        target_info = {'url': 'http://example.com'}

        # Test multiple strategies
        strategies = [
            {'name': 'gradient_guided'},
            {'name': 'lstm_gan'},
            {'name': 'gradient_guided'},
            {'name': 'seq2seq'}
        ]

        results = [
            {'success': True, 'score': 0.9},
            {'success': False, 'score': 0.3},
            {'success': True, 'score': 0.85},
            {'success': True, 'score': 0.7}
        ]

        for strategy, result in zip(strategies, results):
            await coordinator.adapt_to_feedback(target_info, strategy, result)

        # Verify performance tracking
        perf = coordinator.get_strategy_performance()

        assert 'gradient_guided' in perf
        assert perf['gradient_guided']['successes'] == 2
        assert perf['gradient_guided']['failures'] == 0

        assert 'lstm_gan' in perf
        assert perf['lstm_gan']['successes'] == 0
        assert perf['lstm_gan']['failures'] == 1

    @pytest.mark.asyncio
    async def test_export_all_adaptations(self, coordinator, temp_output_dir):
        """Test exporting all adaptation summaries to single report."""
        # Create adaptations for multiple targets
        targets = [
            'http://example1.com',
            'http://example2.com',
            'http://example3.com'
        ]

        for target_url in targets:
            target_info = {'url': target_url}
            strategy = {'name': 'gradient_guided'}
            result = {'success': True, 'score': 0.8}
            await coordinator.adapt_to_feedback(target_info, strategy, result)

        # Export all
        report_path = coordinator.export_all_adaptations()

        assert report_path.exists(), "Export report should be created"

        # Verify report content
        with open(report_path, 'r') as f:
            report = json.load(f)

        assert 'generated_at' in report
        assert report['total_targets'] == 3
        assert 'global_strategy_performance' in report
        assert len(report['targets']) == 3

        for target_url in targets:
            assert target_url in report['targets']

    def test_sanitize_target_id_for_filesystem(self, coordinator):
        """Test that target IDs are sanitized for filesystem safety."""
        target_info = {
            'url': 'https://example.com:8443/api/v1/test'
        }
        strategy = {'name': 'test'}
        result = {'success': True, 'score': 0.8}

        # Execute (should not raise exception)
        import asyncio
        asyncio.run(coordinator.adapt_to_feedback(target_info, strategy, result))

        # Verify sanitized filename exists
        adaptations_dir = coordinator.data_lake_dir
        adaptation_files = list(adaptations_dir.glob('*_adaptation.json'))

        assert len(adaptation_files) == 1
        # Filename should not contain problematic characters
        filename = adaptation_files[0].name
        assert '://' not in filename
        assert '/' not in filename.replace('_adaptation.json', '')

    @pytest.mark.asyncio
    async def test_adaptation_history_truncation(self, coordinator):
        """Test that adaptation history is truncated to last 50 events."""
        target_info = {'url': 'http://example.com'}
        strategy = {'name': 'test'}

        # Generate 100 adaptations
        for i in range(100):
            result = {'success': i % 2 == 0, 'score': i / 100.0}
            await coordinator.adapt_to_feedback(target_info, strategy, result)

        # Retrieve summary
        summary = coordinator.get_target_adaptation_summary('http://example.com')

        # Should only keep last 50 events in persisted summary
        assert len(summary['adaptation_history']) <= 50

        # But internal tracking should have all
        assert len(coordinator.adaptation_history['http://example.com']) == 100

    @pytest.mark.asyncio
    async def test_meta_learning_status_recorded(self, coordinator):
        """Test that meta-learning status is recorded in summaries."""
        target_info = {'url': 'http://example.com'}
        strategy = {'name': 'gradient_guided'}
        result = {'success': True, 'score': 0.8}

        await coordinator.adapt_to_feedback(target_info, strategy, result)

        summary = coordinator.get_target_adaptation_summary('http://example.com')

        assert 'meta_learning' in summary
        assert 'embedding_available' in summary['meta_learning']
        assert 'ml_components_active' in summary['meta_learning']

    @pytest.mark.asyncio
    async def test_atomic_write_prevents_corruption(self, coordinator, temp_output_dir):
        """Test that atomic writes prevent partial file corruption."""
        target_info = {'url': 'http://example.com'}
        strategy = {'name': 'test'}
        result = {'success': True, 'score': 0.8}

        # Simulate write
        await coordinator.adapt_to_feedback(target_info, strategy, result)

        # Verify no .tmp files left behind
        adaptations_dir = temp_output_dir / 'data_lake' / 'adaptations'
        tmp_files = list(adaptations_dir.glob('*.tmp'))
        assert len(tmp_files) == 0, "Temporary files should be cleaned up"

        # Verify .json file is valid
        json_files = list(adaptations_dir.glob('*.json'))
        assert len(json_files) == 1

        with open(json_files[0], 'r') as f:
            data = json.load(f)  # Should not raise exception
            assert 'target' in data


class TestAdaptationRetrievalAndReporting:
    """Test retrieval and reporting functionality."""

    @pytest.fixture
    def coordinator_with_data(self, tmp_path):
        """Create coordinator with sample adaptation data."""
        config = {
            'output': {'directory': str(tmp_path)},
            'mlops': {'adaptive_coordinator': {}}
        }
        coordinator = AdaptiveCoordinator(config)

        # Populate with sample data
        import asyncio
        targets = ['http://a.com', 'http://b.com']
        strategies = ['gradient_guided', 'lstm_gan']

        for target_url in targets:
            for strategy_name in strategies:
                target_info = {'url': target_url}
                strategy = {'name': strategy_name}
                result = {'success': True, 'score': 0.75}
                asyncio.run(coordinator.adapt_to_feedback(target_info, strategy, result))

        return coordinator

    def test_retrieve_nonexistent_target(self, coordinator_with_data):
        """Test retrieving summary for non-existent target."""
        summary = coordinator_with_data.get_target_adaptation_summary('http://nonexistent.com')
        assert summary is None

    def test_retrieve_existing_target(self, coordinator_with_data):
        """Test retrieving summary for existing target."""
        summary = coordinator_with_data.get_target_adaptation_summary('http://a.com')
        assert summary is not None
        assert summary['target']['url'] == 'http://a.com'
        assert len(summary['adaptation_history']) > 0

    def test_export_with_custom_path(self, coordinator_with_data, tmp_path):
        """Test exporting to custom path."""
        custom_path = tmp_path / 'custom_report.json'
        result_path = coordinator_with_data.export_all_adaptations(custom_path)

        assert result_path == custom_path
        assert custom_path.exists()

        with open(custom_path, 'r') as f:
            report = json.load(f)

        assert report['total_targets'] == 2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

from __future__ import annotations

from abbh.analyzers.anomaly.statistical import StatisticalAnomaly


def test_statistical_anomaly_simple_series_outliers():
    sa = StatisticalAnomaly()
    # Series with two strong outliers
    series = [10, 11, 9, 10, 10, 11, 9, 10, 200, -150]
    res = sa.score_series(series)
    assert isinstance(res, dict)
    assert res.get("ok") is True
    # We expect at least one outlier to be detected by either IF or z-score fallback
    assert int(res.get("outliers", 0)) >= 1

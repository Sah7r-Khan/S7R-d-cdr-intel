from cdr_intel.analytics import (
    check_alert,
    cluster,
    is_anomalous,
    risk_band,
    risk_score,
    zscore_outliers,
)


def test_anomaly_threshold():
    assert is_anomalous(101) and not is_anomalous(100)


def test_risk_is_bounded_and_monotonic():
    assert risk_score(0, 0, 0) == 0
    assert risk_score(10_000, 10_000, 10_000) == 100
    assert risk_score(50, 10, 2) < risk_score(150, 10, 2)


def test_bands():
    assert risk_band(10) == "low" and risk_band(50) == "medium" and risk_band(90) == "high"


def test_alert():
    assert check_alert("03001111111", 50) is None
    alert = check_alert("03001111111", 120, contacts=30, towers=4)
    assert alert and "120" in alert.reason and 0 < alert.score <= 100


def test_zscore():
    assert zscore_outliers([10, 11, 9, 10, 12, 10, 11, 9, 10, 500], z=2.5) == [9]
    assert zscore_outliers([1, 1, 1]) == []


def test_cluster_groups_close_points():
    labels = cluster([[0, 0], [0.1, 0], [10, 10], [10.1, 10], [50, -50]], eps=0.3)
    assert labels[0] == labels[1] and labels[2] == labels[3] and labels[4] == -1

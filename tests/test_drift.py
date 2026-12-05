from src.drift import DriftMonitor


def test_warmup_drift_and_recovery():
    monitor = DriftMonitor(0.2, window_size=5, minimum=5)
    for _ in range(4):
        monitor.observe(True)
    assert monitor.snapshot()["status"] == "warming_up"
    monitor.observe(True)
    assert monitor.snapshot()["status"] == "drift"
    for _ in range(4):
        monitor.observe(False)
    assert monitor.snapshot()["status"] == "stable"

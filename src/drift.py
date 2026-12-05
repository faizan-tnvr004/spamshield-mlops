from collections import deque
from threading import Lock


class DriftMonitor:
    """Compare the latest predicted spam share to the training label share."""
    def __init__(self, baseline, window_size=100, minimum=50, threshold=0.15):
        self.baseline = baseline
        self.window = deque(maxlen=window_size)
        self.minimum = minimum
        self.threshold = threshold
        self.lock = Lock()

    def observe(self, spam):
        with self.lock:
            self.window.append(spam)

    def snapshot(self):
        with self.lock:
            count = len(self.window)
            rate = sum(self.window) / count if count else None
        status = "warming_up"
        if count >= self.minimum:
            status = "drift" if abs(rate - self.baseline) >= self.threshold else "stable"
        return dict(status=status, samples=count, spam_rate=rate, training_spam_rate=self.baseline,
                    minimum_samples=self.minimum, window_size=self.window.maxlen, threshold=self.threshold)

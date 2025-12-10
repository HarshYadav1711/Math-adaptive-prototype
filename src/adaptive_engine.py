from typing import Literal, List
import numpy as np

# Optional online model
try:
    from sklearn.linear_model import SGDClassifier
    SKLEARN_AVAILABLE = True
except Exception:
    SGDClassifier = None  # type: ignore
    SKLEARN_AVAILABLE = False

DIFFICULTIES = ["Easy", "Medium", "Hard"]

class AdaptiveEngine:
    """
    Two modes:
     - mode='rule' : deterministic heuristic rules
     - mode='online-ml' : uses an online SGDClassifier to predict change (-1 down, 0 same, +1 up)
    """
    def __init__(self, mode: str = "rule"):
        assert mode in ("rule", "online-ml"), "mode must be 'rule' or 'online-ml'"
        self.mode = mode
        self.model = None
        self._model_initialized = False
        if self.mode == "online-ml" and SKLEARN_AVAILABLE and SGDClassifier is not None:
            # Binary/ternary classifier with partial_fit
            self.model = SGDClassifier(loss="log_loss")  # logistic loss for probabilities

    def _difficulty_index(self, d: str) -> int:
        return DIFFICULTIES.index(d)

    def rule_next(self, current: str, tracker) -> str:
        """
        Simple rules:
        - Look at last 3 attempts: if last 3 correct and avg_time < threshold -> increase
        - If last 3 incorrect or avg_time > high threshold -> decrease
        - Else stay
        Thresholds are adaptive by difficulty.
        """
        idx = self._difficulty_index(current)
        recent = tracker.recent_stats(n=3)
        correct_count = recent["correct_count"]
        avg_time = recent["avg_time"] or 0.0

        # Difficulty specific time thresholds (seconds)
        time_thresholds = {"Easy": 8.0, "Medium": 10.0, "Hard": 15.0}

        if correct_count >= 3 and avg_time < time_thresholds[current]:
            # increase if possible
            if idx < len(DIFFICULTIES) - 1:
                return DIFFICULTIES[idx + 1]
            return current
        if correct_count <= 1 or avg_time > time_thresholds[current] * 1.4:
            # decrease if possible
            if idx > 0:
                return DIFFICULTIES[idx - 1]
            return current
        # otherwise stay
        return current

    def _features_from_stats(self, current: str, tracker):
        # Basic features: accuracy_last5, avg_time_last5, difficulty_index
        last5 = tracker.recent_stats(n=5)
        acc = last5["correct_count"] / last5["n"] if last5["n"] else 0.0
        avg_time = last5["avg_time"]
        d_idx = float(self._difficulty_index(current))
        return np.array([acc, avg_time, d_idx], dtype=float).reshape(1, -1)

    def ml_next(self, current: str, tracker):
        """
        Predict using online ML model whether to -1 (down), 0 (same), +1 (up).
        If model not initialized or confidence low, fall back to rule-based.
        """
        if not SKLEARN_AVAILABLE or self.model is None:
            return self.rule_next(current, tracker)

        X = self._features_from_stats(current, tracker)
        if not self._model_initialized:
            # can't predict reliably - fall back to rule and seed the model later
            return self.rule_next(current, tracker)

        pred = self.model.predict(X)[0]  # -1,0,1
        idx = self._difficulty_index(current)
        new_idx = min(max(0, idx + int(pred)), len(DIFFICULTIES)-1)
        return DIFFICULTIES[new_idx]

    def next_difficulty(self, current: str, tracker):
        if self.mode == "rule":
            return self.rule_next(current, tracker)
        return self.ml_next(current, tracker)

    def update_online(self, current: str, tracker, label_change: int):
        """
        Call after an attempt to update the online model.
        label_change should be -1, 0 or +1 indicating the desired change from current to next.
        """
        if self.mode != "online-ml" or not SKLEARN_AVAILABLE or self.model is None:
            return
        X = self._features_from_stats(current, tracker)
        y = np.array([label_change], dtype=int)
        if not self._model_initialized:
            # initialize with possible classes -1,0,1
            self.model.partial_fit(X, y, classes=np.array([-1, 0, 1]))
            self._model_initialized = True
        else:
            self.model.partial_fit(X, y)

import time
from dataclasses import dataclass, asdict
from typing import List, Dict, Any
import json
import csv
import os

@dataclass
class Attempt:
    prompt: str
    solution: float
    response: str
    correct: bool
    response_time: float
    difficulty: str
    timestamp: float

class Tracker:
    def __init__(self):
        self.attempts: List[Attempt] = []

    def log_attempt(self, prompt: str, solution: float, response: str, correct: bool, response_time: float, difficulty: str):
        a = Attempt(prompt=prompt,
                    solution=solution,
                    response=response,
                    correct=correct,
                    response_time=response_time,
                    difficulty=difficulty,
                    timestamp=time.time())
        self.attempts.append(a)

    def accuracy(self) -> float:
        if not self.attempts:
            return 0.0
        return sum(1 for a in self.attempts if a.correct) / len(self.attempts)

    def avg_response_time(self) -> float:
        if not self.attempts:
            return 0.0
        return sum(a.response_time for a in self.attempts) / len(self.attempts)

    def recent_stats(self, n=5) -> Dict[str, Any]:
        recent = self.attempts[-n:]
        if not recent:
            return {"correct_count": 0, "avg_time": 0}
        correct_count = sum(1 for a in recent if a.correct)
        avg_time = sum(a.response_time for a in recent) / len(recent)
        return {"correct_count": correct_count, "avg_time": avg_time, "n": len(recent)}

    def difficulty_transitions(self) -> List[str]:
        return [a.difficulty for a in self.attempts]

    def to_json(self, path: str):
        data = [asdict(a) for a in self.attempts]
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def to_csv(self, path: str):
        if not self.attempts:
            return
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=list(asdict(self.attempts[0]).keys()))
            writer.writeheader()
            for a in self.attempts:
                writer.writerow(asdict(a))

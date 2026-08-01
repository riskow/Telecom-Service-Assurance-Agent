"""Phase 7 outcome-feedback adaptation without relaxing safety controls."""
from collections import defaultdict


class PlanRanking:
    def __init__(self): self.scores = defaultdict(lambda: 1.0)
    def record(self, plan: str, resolved: bool): self.scores[plan] += 1 if resolved else -1
    def choose(self, approved: list[str]) -> str: return max(approved, key=lambda plan: self.scores[plan])


if __name__ == "__main__":
    ranking = PlanRanking(); approved = ["protected-route", "capacity-scale"]
    print("Before feedback:", ranking.choose(approved), dict(ranking.scores))
    ranking.record("protected-route", False); ranking.record("capacity-scale", True)
    print("After feedback:", ranking.choose(approved), dict(ranking.scores))
    print("Why: failed validation lowered one approved plan; successful validation raised the other.")

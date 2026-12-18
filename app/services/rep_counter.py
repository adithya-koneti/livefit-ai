from app.exercises.strength import ARM_EXERCISES, StrengthRepCounter
from app.exercises.squat.state_machine import SquatStateMachine


class RepCounter:
    def __init__(self, exercise: str):
        self.exercise = exercise
        self.squat = SquatStateMachine() if exercise == "bodyweight_squat" else None
        self.strength = StrengthRepCounter(exercise) if exercise in ARM_EXERCISES else None

    def update(self, features: dict):
        if self.exercise == "bodyweight_squat" and self.squat:
            return self.squat.update(features)
        if self.strength:
            return self.strength.update(features)
        return {"phase": "unknown", "rep_count": 0, "counted": False}

    @property
    def rep_count(self) -> int:
        if self.squat:
            return self.squat.rep_count
        if self.strength:
            return self.strength.rep_count
        return 0

    @property
    def rep_observations(self) -> list[dict]:
        if self.squat:
            return self.squat.rep_observations
        if self.strength:
            return self.strength.rep_observations
        return []

from app.exercises.strength import ARM_EXERCISES, arm_features
from app.exercises.squat.features import squat_features


class MovementService:
    def features(self, exercise: str, landmarks):
        if exercise == "bodyweight_squat":
            return squat_features(landmarks)
        if exercise in ARM_EXERCISES:
            sides = arm_features(landmarks)
            if exercise == "lateral_raise" and len(sides) != 2:
                sides = {}
            return {"sides": sides}
        return {}

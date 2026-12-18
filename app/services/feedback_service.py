from collections import defaultdict
import time

from app.exercises.squat.config import SQUAT_CONFIG


class FeedbackService:
    def __init__(self, cooldown_seconds: float = 4.0):
        self.cooldown_seconds = cooldown_seconds
        self.last_seen = defaultdict(float)

    def cue(self, cue_id: str, message: str, priority: str = "normal"):
        now = time.monotonic()
        if now - self.last_seen[cue_id] < self.cooldown_seconds:
            return None
        self.last_seen[cue_id] = now
        return {"id": cue_id, "message": message, "priority": priority}

    def live_exercise_cue(
        self,
        exercise: str,
        tracking_status: str,
        rep_result: dict,
    ):
        if tracking_status == "unavailable":
            return self.cue(
                "tracking_unavailable",
                "I can't read your movement right now. Please try again in a moment.",
                "high",
            )
        if tracking_status != "usable":
            return self.cue(
                "tracking",
                "Adjust your camera so your body and the moving joints are clearly visible.",
                "high",
            )
        if rep_result.get("phase") == "unknown":
            return self.cue(
                "exercise_view",
                "Move the joints for this exercise into view and hold still for a moment.",
                "high",
            )
        if rep_result.get("form_issue"):
            return self.cue("form", rep_result["form_issue"])
        if not rep_result.get("counted"):
            return None

        if exercise == "bodyweight_squat":
            observation = rep_result.get("observation") or {}
            if observation.get("maximum_trunk_inclination", 0) > SQUAT_CONFIG["trunk_threshold"]:
                return self.cue("trunk", "Try keeping your chest a little taller.")
            if observation.get("minimum_knee_angle", 0) > SQUAT_CONFIG["depth_threshold"]:
                return self.cue(
                    "depth",
                    "Try lowering a little further, only as far as feels comfortable.",
                )
        return None

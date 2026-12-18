from app.exercises.squat.config import SQUAT_CONFIG


class SquatStateMachine:
    def __init__(self):
        self.phase = "standing"
        self.rep_count = 0
        self.minimum_angle = 180
        self.maximum_trunk_angle = 0
        self.standing_hip_y = None
        self.standing_body_height = None
        self.bottom_reached = False
        self.bottom_frame_count = 0
        self.rep_observations = []

    def update(self, features: dict) -> dict:
        knee_angle = features.get("knee_angle")
        maximum_knee_angle = features.get("maximum_knee_angle", knee_angle)
        hip_y = features.get("hip_y")
        body_height = features.get("body_height")
        trunk_angle = features.get("trunk_inclination_proxy")
        if knee_angle is None or hip_y is None or not body_height:
            return {"phase": "unknown", "rep_count": self.rep_count, "counted": False}

        if self.standing_hip_y is None:
            if knee_angle >= SQUAT_CONFIG["standing_knee_angle"] - 5:
                self.standing_hip_y = hip_y
                self.standing_body_height = body_height
            return {"phase": self.phase, "rep_count": self.rep_count, "counted": False}

        hip_drop_ratio = (hip_y - self.standing_hip_y) / self.standing_body_height
        counted = False
        form_issue = None
        if (
            self.phase == "standing"
            and knee_angle < SQUAT_CONFIG["standing_knee_angle"] - 20
            and hip_drop_ratio >= SQUAT_CONFIG["descent_ratio"]
        ):
            self.phase = "descending"
            self.minimum_angle = knee_angle
            self.maximum_trunk_angle = trunk_angle or 0
            self.bottom_reached = False
        elif self.phase == "standing" and knee_angle >= SQUAT_CONFIG["standing_knee_angle"] - 5:
            self.standing_hip_y = self.standing_hip_y * 0.9 + hip_y * 0.1
            self.standing_body_height = (
                self.standing_body_height * 0.9 + body_height * 0.1
            )

        if self.phase in ("descending", "bottom"):
            self.minimum_angle = min(self.minimum_angle, knee_angle)
            self.maximum_trunk_angle = max(self.maximum_trunk_angle, trunk_angle or 0)
            if (
                trunk_angle is not None
                and trunk_angle > SQUAT_CONFIG["trunk_threshold"]
            ):
                form_issue = "Try keeping your chest a little taller."
        if (
            knee_angle < SQUAT_CONFIG["bottom_knee_angle"]
            and maximum_knee_angle <= SQUAT_CONFIG["maximum_knee_angle_at_bottom"]
            and hip_drop_ratio >= SQUAT_CONFIG["bottom_hip_drop_ratio"]
            and self.phase in ("descending", "bottom")
        ):
            self.bottom_frame_count += 1
            if self.bottom_frame_count >= SQUAT_CONFIG["bottom_frames_required"]:
                self.phase = "bottom"
                self.bottom_reached = True
        elif self.phase == "descending":
            self.bottom_frame_count = 0
        if (
            knee_angle > SQUAT_CONFIG["standing_knee_angle"] - 10
            and hip_drop_ratio <= SQUAT_CONFIG["standing_hip_tolerance_ratio"]
            and self.phase in ("bottom", "descending")
        ):
            if self.bottom_reached:
                self.rep_count += 1
                counted = True
                self.rep_observations.append(
                    {
                        "minimum_knee_angle": round(self.minimum_angle, 1),
                        "maximum_trunk_inclination": round(self.maximum_trunk_angle, 1),
                        "hip_drop_ratio": round(hip_drop_ratio, 3),
                    }
                )
            self.phase = "standing"
            self.minimum_angle = 180
            self.maximum_trunk_angle = 0
            self.bottom_reached = False
            self.bottom_frame_count = 0
        return {
            "phase": self.phase,
            "rep_count": self.rep_count,
            "counted": counted,
            "form_issue": form_issue,
            "observation": self.rep_observations[-1] if counted else None,
        }

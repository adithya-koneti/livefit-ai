from app.exercises.squat.features import angle


ARM_EXERCISES = {
    "bicep_curl",
    "overhead_triceps_extension",
    "shoulder_press",
    "lateral_raise",
}

_ARM_LANDMARKS = {
    "left": (11, 13, 15, 23),
    "right": (12, 14, 16, 24),
}

BICEP_CURL_MAX_UPPER_ARM_DRIFT = 12
BICEP_CURL_FORM_CUE = "Keep your upper arm still; move only your forearm."


def arm_features(landmarks):
    if not landmarks:
        return {}

    sides = {}
    for side, (shoulder_index, elbow_index, wrist_index, hip_index) in _ARM_LANDMARKS.items():
        indices = (shoulder_index, elbow_index, wrist_index, hip_index)
        if any(index >= len(landmarks) for index in indices):
            continue
        if any(landmarks[index][3] < 0.4 for index in indices):
            continue

        shoulder = landmarks[shoulder_index][:2]
        elbow = landmarks[elbow_index][:2]
        wrist = landmarks[wrist_index][:2]
        hip = landmarks[hip_index][:2]
        elbow_angle = angle(shoulder, elbow, wrist)
        shoulder_angle = angle(hip, shoulder, elbow)
        if elbow_angle is None or shoulder_angle is None:
            continue
        sides[side] = {
            "elbow_angle": round(elbow_angle, 1),
            "shoulder_angle": round(shoulder_angle, 1),
            "visibility": min(landmarks[index][3] for index in indices),
        }
    return sides


class StrengthRepCounter:
    def __init__(self, exercise: str):
        self.exercise = exercise
        self.phase = "ready"
        self.rep_count = 0
        self.active_side = None
        self.rep_observations = []
        self.curl_start_shoulder_angle = None

    def _select_side(self, features: dict):
        sides = features.get("sides", {})
        if (
            self.active_side in sides
            and sides[self.active_side].get("visibility", 0) >= 0.55
        ):
            return sides[self.active_side]
        if self.active_side is not None:
            self.phase = "ready"
            self.active_side = None
            self.curl_start_shoulder_angle = None
            return None
        sides = {
            side: values
            for side, values in sides.items()
            if values.get("visibility", 0) >= 0.55
        }
        if not sides:
            return None
        self.active_side = max(
            sides,
            key=lambda side: sides[side]["visibility"],
        )
        return sides[self.active_side]

    def update(self, features: dict) -> dict:
        side = self._select_side(features)
        if side is None:
            return {
                "phase": "unknown",
                "rep_count": self.rep_count,
                "counted": False,
                "form_issue": None,
            }

        elbow = side["elbow_angle"]
        shoulder = side["shoulder_angle"]
        counted = False
        form_issue = None

        if self.exercise == "bicep_curl":
            if self.phase == "ready":
                if elbow >= 145 and shoulder <= 55:
                    self.phase = "extended"
                    self.curl_start_shoulder_angle = shoulder
                elif elbow >= 140 and shoulder > 55:
                    form_issue = BICEP_CURL_FORM_CUE
            elif self.phase == "extended":
                if self._curl_upper_arm_moved(shoulder):
                    self.phase = "invalid"
                    form_issue = BICEP_CURL_FORM_CUE
                elif elbow <= 75:
                    self.phase = "contracted"
            elif self.phase == "contracted":
                if self._curl_upper_arm_moved(shoulder):
                    self.phase = "invalid"
                    form_issue = BICEP_CURL_FORM_CUE
                elif elbow >= 150:
                    counted = True
                    self.phase = "extended"
                    self.curl_start_shoulder_angle = shoulder
            elif self.phase == "invalid":
                if elbow >= 145 and shoulder <= 55:
                    self.phase = "extended"
                    self.curl_start_shoulder_angle = shoulder
                else:
                    if self._curl_upper_arm_moved(shoulder):
                        form_issue = BICEP_CURL_FORM_CUE

        elif self.exercise == "overhead_triceps_extension":
            if shoulder < 115:
                form_issue = "Keep your upper arm pointing overhead."
                if self.phase == "ready":
                    return self._result(form_issue=form_issue)
            if self.phase in ("ready", "flexed"):
                if elbow <= 105 and shoulder >= 115:
                    self.phase = "flexed"
                elif self.phase == "flexed" and elbow >= 150 and shoulder >= 115:
                    counted = True
                    self.phase = "extended"
            elif self.phase == "extended" and elbow <= 105 and shoulder >= 115:
                self.phase = "flexed"

        elif self.exercise == "shoulder_press":
            at_bottom = elbow <= 125 and 35 <= shoulder <= 115
            at_top = elbow >= 145 and shoulder >= 120
            if self.phase in ("ready", "bottom") and at_bottom:
                self.phase = "bottom"
            elif self.phase == "bottom" and at_top:
                self.phase = "top"
            elif self.phase == "top" and at_bottom:
                counted = True
                self.phase = "bottom"

        elif self.exercise == "lateral_raise":
            if self.phase in ("ready", "lowered"):
                if shoulder <= 35:
                    self.phase = "lowered"
                elif shoulder >= 60 and shoulder <= 120:
                    if self.phase == "lowered":
                        self.phase = "raised"
            elif self.phase == "raised":
                if shoulder > 125:
                    form_issue = "Raise your arms out to the sides, not above your head."
                elif shoulder <= 35:
                    counted = True
                    self.phase = "lowered"

        if counted:
            self.rep_count += 1
            self.rep_observations.append(
                {
                    "elbow_angle": elbow,
                    "shoulder_angle": shoulder,
                    "side": self.active_side,
                }
            )
        return self._result(counted=counted, form_issue=form_issue)

    def _curl_upper_arm_moved(self, shoulder_angle: float) -> bool:
        return (
            shoulder_angle > 55
            or self.curl_start_shoulder_angle is None
            or abs(shoulder_angle - self.curl_start_shoulder_angle)
            > BICEP_CURL_MAX_UPPER_ARM_DRIFT
        )

    def _result(self, counted: bool = False, form_issue: str | None = None) -> dict:
        return {
            "phase": self.phase,
            "rep_count": self.rep_count,
            "counted": counted,
            "form_issue": form_issue,
        }

from app.exercises.squat.config import SQUAT_CONFIG


def evaluate_squat(features: dict, rep_count: int = 0):
    observations = []
    knee_angle = features.get("knee_angle", features.get("left_knee_angle"))
    if knee_angle is not None:
        if knee_angle < SQUAT_CONFIG["depth_threshold"]:
            observations.append({
                "id": "obs_depth",
                "category": "depth",
                "label": "Estimated squat depth appears deep",
                "evidence": {"metric": "estimated_knee_angle", "value": knee_angle, "unit": "degrees"},
                "confidence": 0.72,
                "severity": "low",
            })
        elif knee_angle > SQUAT_CONFIG["depth_threshold"] + 18:
            observations.append({
                "id": "obs_depth",
                "category": "depth",
                "label": "Squat depth may be limited",
                "evidence": {"metric": "estimated_knee_angle", "value": knee_angle, "unit": "degrees"},
                "confidence": 0.68,
                "severity": "medium",
            })

    trunk = features.get("trunk_inclination_proxy")
    if trunk is not None and trunk > SQUAT_CONFIG["trunk_threshold"]:
        observations.append({
            "id": "obs_trunk",
            "category": "trunk",
            "label": "Your torso angle is more inclined than the heuristic threshold",
            "evidence": {"metric": "trunk_inclination_proxy", "value": trunk, "unit": "degrees"},
            "confidence": 0.58,
            "severity": "low",
        })
    return observations

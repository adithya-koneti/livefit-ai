import math
import numpy as np


def angle(a, b, c):
    """Angle ABC in degrees from x/y landmark coordinates."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    c = np.asarray(c, dtype=float)
    ba = a - b
    bc = c - b
    denom = np.linalg.norm(ba) * np.linalg.norm(bc)
    if denom == 0:
        return None
    cosine = float(np.dot(ba, bc) / denom)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def squat_features(landmarks):
    if not landmarks:
        return {}

    def visible(index):
        return index < len(landmarks) and landmarks[index][3] >= 0.35

    knee_angles = []
    for hip_index, knee_index, ankle_index in ((23, 25, 27), (24, 26, 28)):
        if all(visible(index) for index in (hip_index, knee_index, ankle_index)):
            knee_angle = angle(
                landmarks[hip_index][:2],
                landmarks[knee_index][:2],
                landmarks[ankle_index][:2],
            )
            if knee_angle is not None:
                knee_angles.append(knee_angle)
    if not knee_angles:
        return {}

    visible_hips = [landmarks[index][1] for index in (23, 24) if visible(index)]
    visible_shoulders = [landmarks[index][1] for index in (11, 12) if visible(index)]
    visible_ankles = [landmarks[index][1] for index in (27, 28) if visible(index)]
    if not visible_hips or not visible_shoulders or not visible_ankles:
        return {}

    torso_angles = []
    for hip_index, shoulder_index in ((23, 11), (24, 12)):
        if visible(hip_index) and visible(shoulder_index):
            hip = landmarks[hip_index][:2]
            shoulder = landmarks[shoulder_index][:2]
            vertical = abs(shoulder[1] - hip[1])
            horizontal = abs(shoulder[0] - hip[0])
            if vertical or horizontal:
                torso_angles.append(math.degrees(math.atan2(horizontal, vertical)))

    shoulder_y = sum(visible_shoulders) / len(visible_shoulders)
    ankle_y = sum(visible_ankles) / len(visible_ankles)
    body_height = ankle_y - shoulder_y
    if body_height <= 0:
        return {}

    return {
        "knee_angle": round(sum(knee_angles) / len(knee_angles), 1),
        "maximum_knee_angle": round(max(knee_angles), 1),
        "left_knee_angle": round(knee_angles[0], 1),
        "hip_y": sum(visible_hips) / len(visible_hips),
        "body_height": body_height,
        "trunk_inclination_proxy": (
            round(sum(torso_angles) / len(torso_angles), 1)
            if torso_angles
            else None
        ),
    }

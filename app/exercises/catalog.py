EXERCISES = {
    "bodyweight_squat": {
        "label": "Bodyweight squat",
        "camera_view": "Side view; keep your full body in frame.",
    },
    "bicep_curl": {
        "label": "Bicep curl",
        "camera_view": "Face the camera slightly from the side; keep your arm in view.",
    },
    "overhead_triceps_extension": {
        "label": "Overhead triceps extension",
        "camera_view": "Face the camera slightly from the side; keep your elbow and hand in view.",
    },
    "shoulder_press": {
        "label": "Shoulder press",
        "camera_view": "Face the camera slightly from the side; keep your full upper body in view.",
    },
    "lateral_raise": {
        "label": "Lateral raise",
        "camera_view": "Face the camera; keep both arms visible from the front.",
    },
}


def exercise_label(exercise: str) -> str:
    return EXERCISES.get(exercise, EXERCISES["bodyweight_squat"])["label"]

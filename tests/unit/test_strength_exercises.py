import pytest

from app.exercises.strength import StrengthRepCounter, arm_features
from app.services.movement_service import MovementService
from app.services.rep_counter import RepCounter


def frame(elbow_angle, shoulder_angle, side="left"):
    return {
        "sides": {
            side: {
                "elbow_angle": elbow_angle,
                "shoulder_angle": shoulder_angle,
                "visibility": 0.9,
            }
        }
    }


@pytest.mark.parametrize(
    ("exercise", "movement"),
    [
        ("bicep_curl", [(165, 15), (60, 15), (165, 15)]),
        (
            "overhead_triceps_extension",
            [(90, 150), (165, 150), (90, 150)],
        ),
        ("shoulder_press", [(110, 75), (160, 145), (110, 75)]),
        ("lateral_raise", [(165, 10), (165, 85), (165, 10)]),
    ],
)
def test_arm_exercise_counts_a_complete_movement_only(exercise, movement):
    counter = StrengthRepCounter(exercise)

    results = [counter.update(frame(*position)) for position in movement]

    assert sum(result["counted"] for result in results) == 1
    assert counter.rep_count == 1


def test_bicep_curl_does_not_count_when_upper_arm_swings():
    counter = StrengthRepCounter("bicep_curl")

    counter.update(frame(165, 15))
    counter.update(frame(60, 15))
    result = counter.update(frame(165, 70))
    resumed = counter.update(frame(165, 15))

    assert result["counted"] is False
    assert result["rep_count"] == 0
    assert result["form_issue"] == "Keep your upper arm still; move only your forearm."
    assert resumed["counted"] is False


def test_bicep_curl_invalidates_upper_arm_drift_even_below_absolute_angle_limit():
    counter = StrengthRepCounter("bicep_curl")

    counter.update(frame(165, 15))
    result = counter.update(frame(60, 30))
    returned_to_start = counter.update(frame(165, 15))

    assert result["phase"] == "invalid"
    assert result["counted"] is False
    assert result["form_issue"] == "Keep your upper arm still; move only your forearm."
    assert returned_to_start["counted"] is False
    assert counter.rep_count == 0


def test_bicep_curl_allows_small_upper_arm_tracking_variation():
    counter = StrengthRepCounter("bicep_curl")

    counter.update(frame(165, 15))
    counter.update(frame(60, 27))
    result = counter.update(frame(165, 15))

    assert result["counted"] is True
    assert counter.rep_count == 1


def test_bicep_curl_requires_a_full_extension_before_counting():
    counter = StrengthRepCounter("bicep_curl")

    counter.update(frame(60, 15))
    partial_start = counter.update(frame(165, 15))

    assert partial_start["counted"] is False
    assert partial_start["rep_count"] == 0

    counter.update(frame(60, 15))
    complete_rep = counter.update(frame(165, 15))

    assert complete_rep["counted"] is True
    assert complete_rep["rep_count"] == 1


def test_strength_counter_resets_an_incomplete_rep_when_tracking_is_lost():
    counter = StrengthRepCounter("bicep_curl")

    counter.update(frame(165, 15))
    counter.update(frame(60, 15))
    lost = counter.update({"sides": {}})
    recovered = counter.update(frame(165, 15))

    assert lost["phase"] == "unknown"
    assert recovered["counted"] is False
    assert recovered["rep_count"] == 0


def test_strength_counter_ignores_low_confidence_active_side():
    counter = StrengthRepCounter("bicep_curl")

    counter.update(frame(165, 15))
    counter.update(frame(60, 15))
    low_confidence = frame(165, 15)
    low_confidence["sides"]["left"]["visibility"] = 0.45
    result = counter.update(low_confidence)

    assert result["phase"] == "unknown"
    assert result["counted"] is False
    assert result["rep_count"] == 0


def test_rep_counter_supports_selected_arm_exercise():
    counter = RepCounter("lateral_raise")

    counter.update(frame(165, 10))
    counter.update(frame(165, 85))
    result = counter.update(frame(165, 10))

    assert result["rep_count"] == 1


def test_arm_features_use_visible_shoulders_elbows_and_wrists():
    landmarks = [(0.0, 0.0, 0.0, 0.0) for _ in range(33)]
    for index, point in {
        11: (0.4, 0.2),
        13: (0.4, 0.4),
        15: (0.4, 0.6),
        23: (0.4, 0.5),
    }.items():
        landmarks[index] = (*point, 0.0, 0.9)

    features = arm_features(landmarks)

    assert features["left"]["elbow_angle"] == 180
    assert features["left"]["shoulder_angle"] == 0


def test_lateral_raise_requires_both_arms_visible():
    landmarks = [(0.0, 0.0, 0.0, 0.0) for _ in range(33)]
    for index, point in {
        11: (0.4, 0.2),
        13: (0.4, 0.4),
        15: (0.4, 0.6),
        23: (0.4, 0.5),
    }.items():
        landmarks[index] = (*point, 0.0, 0.9)

    features = MovementService().features("lateral_raise", landmarks)

    assert features == {"sides": {}}

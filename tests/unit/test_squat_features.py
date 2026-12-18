import math
from app.exercises.squat.features import angle
from app.exercises.squat.state_machine import SquatStateMachine


def test_right_angle_calculation():
    assert math.isclose(angle((0, 1), (0, 0), (1, 0)), 90, abs_tol=0.01)


def test_squat_rep_is_counted_once_per_down_up_cycle():
    counter = SquatStateMachine()
    standing = {
        "knee_angle": 170,
        "hip_y": 0.55,
        "body_height": 0.65,
        "trunk_inclination_proxy": 20,
    }
    assert counter.update(standing)["counted"] is False
    counter.update(standing)
    assert counter.update({**standing, "knee_angle": 138, "hip_y": 0.58})["counted"] is False
    assert counter.update({**standing, "knee_angle": 120, "hip_y": 0.61})["counted"] is False
    assert counter.update({**standing, "knee_angle": 120, "hip_y": 0.61})["counted"] is False
    assert counter.update({**standing, "knee_angle": 165, "hip_y": 0.56})["counted"] is True
    assert counter.update(standing)["counted"] is False


def test_kicking_a_bent_leg_does_not_count_as_a_squat():
    counter = SquatStateMachine()
    standing = {
        "knee_angle": 170,
        "hip_y": 0.55,
        "body_height": 0.65,
        "trunk_inclination_proxy": 20,
    }
    counter.update(standing)

    kick = counter.update({**standing, "knee_angle": 100, "hip_y": 0.56})
    recovered = counter.update({**standing, "knee_angle": 165, "hip_y": 0.55})

    assert kick["phase"] == "standing"
    assert recovered["counted"] is False
    assert recovered["rep_count"] == 0


def test_shallow_knee_bend_without_squat_depth_does_not_count():
    counter = SquatStateMachine()
    standing = {
        "knee_angle": 170,
        "hip_y": 0.55,
        "body_height": 0.65,
        "trunk_inclination_proxy": 20,
    }
    counter.update(standing)
    counter.update({**standing, "knee_angle": 138, "hip_y": 0.58})
    shallow = counter.update({**standing, "knee_angle": 130, "hip_y": 0.59})
    recovered = counter.update({**standing, "knee_angle": 165, "hip_y": 0.56})

    assert shallow["phase"] == "descending"
    assert recovered["counted"] is False


def test_squat_state_machine_flags_trunk_lean_during_descent():
    counter = SquatStateMachine()
    standing = {
        "knee_angle": 170,
        "hip_y": 0.55,
        "body_height": 0.65,
        "trunk_inclination_proxy": 20,
    }
    counter.update(standing)

    descent = counter.update(
        {**standing, "knee_angle": 138, "hip_y": 0.58, "trunk_inclination_proxy": 60}
    )

    assert descent["form_issue"] == "Try keeping your chest a little taller."


def test_one_fully_extended_knee_does_not_qualify_as_squat_depth():
    counter = SquatStateMachine()
    standing = {
        "knee_angle": 170,
        "maximum_knee_angle": 170,
        "hip_y": 0.55,
        "body_height": 0.65,
        "trunk_inclination_proxy": 20,
    }
    counter.update(standing)
    counter.update(
        {
            **standing,
            "knee_angle": 120,
            "maximum_knee_angle": 170,
            "hip_y": 0.61,
        }
    )
    shallow = counter.update(
        {
            **standing,
            "knee_angle": 120,
            "maximum_knee_angle": 170,
            "hip_y": 0.61,
        }
    )

    assert shallow["phase"] == "descending"
    assert shallow["counted"] is False

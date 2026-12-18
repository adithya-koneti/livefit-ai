from app.services.feedback_service import FeedbackService


def test_feedback_cooldown_prevents_duplicates():
    feedback = FeedbackService(cooldown_seconds=10)
    first = feedback.cue("depth", "Try a little more depth.")
    second = feedback.cue("depth", "Try a little more depth.")
    assert first is not None
    assert second is None


def test_squat_depth_cue_only_follows_a_completed_shallow_rep():
    feedback = FeedbackService(cooldown_seconds=0)

    assert feedback.live_exercise_cue(
        "bodyweight_squat",
        "usable",
        {"counted": False},
    ) is None
    cue = feedback.live_exercise_cue(
        "bodyweight_squat",
        "usable",
        {
            "counted": True,
            "observation": {
                "minimum_knee_angle": 135,
                "maximum_trunk_inclination": 25,
            },
        },
    )

    assert cue["id"] == "depth"
    assert "lowering a little further" in cue["message"]


def test_normal_squat_rep_does_not_trigger_a_spoken_cue():
    feedback = FeedbackService(cooldown_seconds=0)

    cue = feedback.live_exercise_cue(
        "bodyweight_squat",
        "usable",
        {
            "counted": True,
            "observation": {
                "minimum_knee_angle": 100,
                "maximum_trunk_inclination": 25,
            },
        },
    )

    assert cue is None


def test_normal_arm_rep_does_not_trigger_a_spoken_cue():
    feedback = FeedbackService(cooldown_seconds=0)

    cue = feedback.live_exercise_cue(
        "shoulder_press",
        "usable",
        {"phase": "top", "counted": True},
    )

    assert cue is None


def test_squat_form_issue_triggers_an_immediate_spoken_cue():
    feedback = FeedbackService(cooldown_seconds=0)

    cue = feedback.live_exercise_cue(
        "bodyweight_squat",
        "usable",
        {"form_issue": "Try keeping your chest a little taller."},
    )

    assert cue["message"] == "Try keeping your chest a little taller."


def test_squat_trunk_cue_takes_priority_over_neutral_rep_cue():
    feedback = FeedbackService(cooldown_seconds=0)

    cue = feedback.live_exercise_cue(
        "bodyweight_squat",
        "usable",
        {
            "counted": True,
            "observation": {
                "minimum_knee_angle": 100,
                "maximum_trunk_inclination": 65,
            },
        },
    )

    assert cue["id"] == "trunk"


def test_live_squat_feedback_prioritizes_camera_position():
    feedback = FeedbackService(cooldown_seconds=0)

    cue = feedback.live_exercise_cue("bodyweight_squat", "uncertain", {})

    assert cue["id"] == "tracking"
    assert "moving joints" in cue["message"]

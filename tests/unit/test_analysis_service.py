from pathlib import Path

import cv2
import numpy as np

import app.services.analysis_service as analysis_service
from app.services.analysis_service import summarize_observations


def test_squat_observations_aggregate_completed_reps():
    observations = summarize_observations(
        "bodyweight_squat",
        [
            {"minimum_knee_angle": 110, "maximum_trunk_inclination": 20},
            {"minimum_knee_angle": 145, "maximum_trunk_inclination": 60},
            {"minimum_knee_angle": 140, "maximum_trunk_inclination": 64},
        ],
        {},
    )

    by_label = {observation["label"]: observation for observation in observations}
    assert "Estimated squat depth appears deep" not in by_label
    assert by_label["Squat depth may be limited"]["evidence"]["value"] == 2
    assert (
        by_label[
            "Your torso angle is more inclined than the heuristic threshold"
        ]["evidence"]["value"]
        == 2
    )


def test_squat_reports_repeated_trunk_issue_without_a_completed_rep():
    observations = summarize_observations(
        "bodyweight_squat",
        [],
        {"Try keeping your chest a little taller.": 3},
    )

    assert len(observations) == 1
    assert observations[0]["evidence"]["value"] == 3
    assert observations[0]["evidence"]["unit"] == "sampled frames"


def test_arm_observation_ignores_single_frame_form_noise():
    observations = summarize_observations(
        "bicep_curl",
        [],
        {
            "Keep your upper arm close to your side.": 1,
            "Another repeated cue.": 2,
        },
    )

    assert [observation["label"] for observation in observations] == [
        "Another repeated cue."
    ]


def test_video_analysis_keeps_eight_fps_sampling_and_resizes_inference_frames(
    monkeypatch,
):
    class Capture:
        def __init__(self):
            self.remaining_frames = 16

        def isOpened(self):
            return True

        def get(self, property_id):
            return 16 if property_id == cv2.CAP_PROP_FPS else 0

        def read(self):
            if not self.remaining_frames:
                return False, None
            self.remaining_frames -= 1
            return True, np.zeros((720, 1280, 3), dtype=np.uint8)

        def release(self):
            pass

    class Pose:
        def __init__(self):
            self.frame_sizes = []
            self.closed = False

        def process_frame(self, frame, timestamp_ms, exercise):
            self.frame_sizes.append(frame.shape[:2])
            return None, {"status": "lost"}

        def close(self):
            self.closed = True

    capture = Capture()
    pose = Pose()
    monkeypatch.setattr(analysis_service.cv2, "VideoCapture", lambda _: capture)
    monkeypatch.setattr(analysis_service, "PoseService", lambda: pose)

    result = analysis_service.AnalysisService().analyze_video(Path("unused.mp4"))

    assert len(pose.frame_sizes) == 8
    assert all(max(size) == 640 for size in pose.frame_sizes)
    assert pose.closed
    assert result["metrics"]["sampled_frames"] == 8

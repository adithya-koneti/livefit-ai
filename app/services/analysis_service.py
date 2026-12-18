from pathlib import Path
import cv2

from app.exercises.squat.config import SQUAT_CONFIG
from app.exercises.squat.rules import evaluate_squat
from app.services.movement_service import MovementService
from app.services.pose_service import PoseService
from app.services.rep_counter import RepCounter


MAX_ANALYSIS_FRAME_SIZE = 640
MIN_FORM_ISSUE_FRAMES = 2


def summarize_observations(
    exercise: str,
    rep_observations: list[dict],
    form_issue_frames: dict[str, int],
) -> list[dict]:
    observations = []

    if exercise == "bodyweight_squat":
        aggregated = {}
        for rep in rep_observations:
            rep_findings = evaluate_squat(
                {
                    "knee_angle": rep["minimum_knee_angle"],
                    "trunk_inclination_proxy": rep["maximum_trunk_inclination"],
                }
            )
            for finding in rep_findings:
                if finding["label"] == "Estimated squat depth appears deep":
                    continue
                entry = aggregated.setdefault(
                    finding["id"],
                    {**finding, "count": 0},
                )
                entry["count"] += 1

        for finding in aggregated.values():
            finding["evidence"] = {
                "metric": "affected_repetitions",
                "value": finding.pop("count"),
                "unit": "reps",
            }
            observations.append(finding)
        if (
            not any(finding["id"] == "obs_trunk" for finding in observations)
            and form_issue_frames.get("Try keeping your chest a little taller.", 0)
            >= MIN_FORM_ISSUE_FRAMES
        ):
            observations.append(
                {
                    "id": "obs_trunk",
                    "category": "trunk",
                    "label": "Your torso angle is more inclined than the heuristic threshold",
                    "evidence": {
                        "metric": "frames_with_issue",
                        "value": form_issue_frames[
                            "Try keeping your chest a little taller."
                        ],
                        "unit": "sampled frames",
                    },
                    "confidence": 0.55,
                    "severity": "low",
                }
            )
        return observations

    for form_issue, frame_count in form_issue_frames.items():
        if frame_count < MIN_FORM_ISSUE_FRAMES:
            continue
        observations.append(
            {
                "id": "obs_form",
                "category": "form",
                "label": form_issue,
                "evidence": {
                    "metric": "frames_with_issue",
                    "value": frame_count,
                    "unit": "sampled frames",
                },
                "confidence": 0.55,
                "severity": "low",
            }
        )
    return observations


class AnalysisService:
    def __init__(self):
        self.pose = PoseService()
        self.movement = MovementService()

    def analyze_video(self, path: Path, exercise: str = "bodyweight_squat"):
        capture = cv2.VideoCapture(str(path))
        try:
            if not capture.isOpened():
                raise ValueError("Video could not be decoded for analysis")

            rep_counter = RepCounter(exercise)
            features_over_time = []
            tracking_statuses = []
            form_issue_frames = {}

            fps = capture.get(cv2.CAP_PROP_FPS) or 30
            frame_index = 0
            sample_every = max(1, int(fps / 8))
            while True:
                ok, frame = capture.read()
                if not ok:
                    break
                if frame_index % sample_every == 0:
                    height, width = frame.shape[:2]
                    largest_dimension = max(height, width)
                    if largest_dimension > MAX_ANALYSIS_FRAME_SIZE:
                        scale = MAX_ANALYSIS_FRAME_SIZE / largest_dimension
                        frame = cv2.resize(
                            frame,
                            (round(width * scale), round(height * scale)),
                            interpolation=cv2.INTER_AREA,
                        )

                    timestamp_ms = int(frame_index * 1000 / fps)
                    landmarks, tracking = self.pose.process_frame(
                        frame,
                        timestamp_ms,
                        exercise,
                    )
                    tracking_statuses.append(tracking["status"])
                    features = {}
                    if landmarks and tracking["status"] == "usable":
                        features = self.movement.features(exercise, landmarks)
                        if features:
                            features_over_time.append(features)
                    rep_result = rep_counter.update(features)
                    form_issue = rep_result.get("form_issue")
                    if form_issue:
                        form_issue_frames[form_issue] = (
                            form_issue_frames.get(form_issue, 0) + 1
                        )
                frame_index += 1

            usable = sum(status == "usable" for status in tracking_statuses)
            tracking_status = (
                "usable"
                if usable and usable >= max(1, len(tracking_statuses) // 2)
                else "uncertain" if tracking_statuses else "lost"
            )
            metrics = {
                "sampled_frames": len(tracking_statuses),
                "usable_frames": usable,
                "mean_knee_angle": (
                    round(
                        sum(features["knee_angle"] for features in features_over_time)
                        / len(features_over_time),
                        1,
                    )
                    if exercise == "bodyweight_squat" and features_over_time
                    else None
                ),
            }
            limitations = [
                "A 2D side-view estimate cannot fully assess three-dimensional movement.",
                "This result is a movement-screening heuristic, not a medical assessment.",
            ]
            if not features_over_time:
                limitations.insert(
                    0,
                    "Insufficient reliable landmarks were detected; unable to assess technique.",
                )
            return {
                "rep_count": rep_counter.rep_count,
                "tracking_quality": {
                    "status": tracking_status,
                    "notes": (
                        ["Required landmarks visible in most frames"]
                        if tracking_status == "usable"
                        else ["Tracking quality was insufficient for confident assessment"]
                    ),
                },
                "observations": summarize_observations(
                    exercise,
                    rep_counter.rep_observations,
                    form_issue_frames,
                ),
                "metrics": metrics,
                "limitations": limitations,
            }
        finally:
            capture.release()
            self.pose.close()

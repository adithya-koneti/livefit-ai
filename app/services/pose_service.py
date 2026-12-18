import logging
from pathlib import Path
import time
from urllib.request import urlopen

import cv2

try:
    import mediapipe as mp
except ImportError:
    mp = None

logger = logging.getLogger(__name__)

MODEL_PATH = Path("data/models/pose_landmarker_lite.task")
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_lite/float16/1/pose_landmarker_lite.task"
)


class PoseService:
    def __init__(self):
        self.pose = None
        self.error = None
        self.timestamp_ms = 0
        try:
            if mp is None:
                raise RuntimeError("MediaPipe is not installed")
            model_path = self._ensure_model()
            options = mp.tasks.vision.PoseLandmarkerOptions(
                base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
                running_mode=mp.tasks.vision.RunningMode.VIDEO,
                num_poses=1,
                min_pose_detection_confidence=0.5,
                min_pose_presence_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            self.pose = mp.tasks.vision.PoseLandmarker.create_from_options(options)
        except Exception as exc:
            self.error = str(exc)
            logger.exception("MediaPipe Pose Landmarker could not be initialized")

    @staticmethod
    def _ensure_model() -> Path:
        if MODEL_PATH.is_file():
            return MODEL_PATH
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = MODEL_PATH.with_suffix(".task.download")
        try:
            with urlopen(MODEL_URL, timeout=30) as response, temporary_path.open("wb") as target:
                target.write(response.read())
            temporary_path.replace(MODEL_PATH)
        finally:
            if temporary_path.exists():
                temporary_path.unlink()
        return MODEL_PATH

    def process_frame(
        self,
        frame,
        timestamp_ms: int | None = None,
        exercise: str = "bodyweight_squat",
    ):
        if self.pose is None:
            return None, {
                "status": "unavailable",
                "notes": [f"Pose tracking unavailable: {self.error or 'model initialization failed'}"],
            }
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        requested_timestamp = (
            time.monotonic_ns() // 1_000_000
            if timestamp_ms is None
            else timestamp_ms
        )
        self.timestamp_ms = max(self.timestamp_ms + 1, requested_timestamp)
        result = self.pose.detect_for_video(image, self.timestamp_ms)
        if not result.pose_landmarks:
            return None, {"status": "lost", "notes": ["No person or required landmarks detected"]}
        landmarks = [
            (landmark.x, landmark.y, landmark.z, landmark.visibility)
            for landmark in result.pose_landmarks[0]
        ]
        if exercise == "bodyweight_squat":
            required = [landmarks[index] for index in (23, 25, 27, 11)]
            if any(landmark[3] < 0.55 for landmark in required):
                return landmarks, {
                    "status": "uncertain",
                    "notes": ["Keep your hips, knees, ankles, and shoulder visible."],
                }
        else:
            arm_sides = ((11, 13, 15, 23), (12, 14, 16, 24))
            visible_sides = [
                all(landmarks[index][3] >= 0.55 for index in side)
                for side in arm_sides
            ]
            required_sides = (
                all(visible_sides)
                if exercise == "lateral_raise"
                else any(visible_sides)
            )
            if not required_sides:
                return landmarks, {
                    "status": "uncertain",
                    "notes": [
                        "Keep your shoulder, elbow, hand, and hip visible."
                        if exercise != "lateral_raise"
                        else "Keep both arms and shoulders visible."
                    ],
                }
        return landmarks, {"status": "usable", "notes": ["Required landmarks visible"]}

    def close(self):
        if self.pose is not None:
            self.pose.close()
            self.pose = None

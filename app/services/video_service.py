from pathlib import Path
import cv2


class VideoService:
    def __init__(self, storage_dir: str = "data/videos"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def save(self, session_id: str, filename: str, content: bytes) -> Path:
        suffix = Path(filename).suffix.lower()
        path = self.storage_dir / f"{session_id}{suffix}"
        path.write_bytes(content)
        return path

    def validate(self, path: Path, max_mb: int, max_seconds: int):
        errors = []
        if path.suffix.lower() not in (".mp4", ".mov"):
            errors.append("Unsupported format. Upload MP4 or MOV.")
        if path.stat().st_size > max_mb * 1024 * 1024:
            errors.append(f"Video exceeds the {max_mb} MB limit.")
        capture = cv2.VideoCapture(str(path))
        if not capture.isOpened():
            errors.append("Video could not be decoded.")
            return errors
        fps = capture.get(cv2.CAP_PROP_FPS) or 0
        frames = capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0
        duration = frames / fps if fps else 0
        capture.release()
        if duration > max_seconds:
            errors.append(f"Video exceeds the {max_seconds}-second limit.")
        return errors

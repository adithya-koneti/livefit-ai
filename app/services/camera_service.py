import cv2


class CameraService:
    def decode_image(self, image_bytes: bytes):
        import numpy as np
        arr = np.frombuffer(image_bytes, dtype=np.uint8)
        return cv2.imdecode(arr, cv2.IMREAD_COLOR)

"""face_track.py: where his face is on every frame, and the square that follows it. A part of face_circle.py.

The numbers are quantum's circle, the one Mike picked as the standard (2027-01-01): the square follows a SMOOTHED face, so a
lean carries the picture with him while a nod or a word still moves him a little inside the circle.
"""
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np

type Floats = Any         # a numpy array of floats (the type checker runs without numpy)

SMOOTH_S = 0.6            # how slowly the square follows (one sigma of the smoothing): quantum's 18 frames at 30 fps
FACE_SHARE = 0.46         # his face's width in the circle's width (quantum 0.40; a webcam panel has less room around him)
FACE_Y = 0.49             # where the middle of his face sits, from the top of the circle: his hair needs the room
MAX_STRETCH = 0.03        # how much of the square may lie past the webcam's edge (mirrored there: more shows his curls twice)
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"


class Face(NamedTuple):
    x: float              # the middle of his face, in webcam pixels
    y: float
    width: float


Detector = Callable[[Any], Face | None]


def face_detector(model: Path) -> Detector:
    """Google's face landmarker (free, runs here). Its model is fetched once, into the shared cache."""
    import mediapipe as mp                                       # slow to load, and the check machine doesn't have it
    from mediapipe.tasks.python import BaseOptions, vision
    if not model.is_file():
        urllib.request.urlretrieve(MODEL_URL, model)
    landmarker = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(model)), min_face_detection_confidence=0.3))

    def find(rgb: Any) -> Face | None:
        h, w = rgb.shape[:2]
        found = landmarker.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)).face_landmarks
        if not found:
            return None
        xs, ys = [p.x * w for p in found[0]], [p.y * h for p in found[0]]
        return Face((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs))

    return find


def fill_gaps(faces: list[Face | None]) -> Floats:
    """One row (x, y, width) a frame: a frame where no face was found gets the line between its neighbours."""
    seen = [i for i, f in enumerate(faces) if f is not None]
    if not seen:
        raise ValueError("no face in any frame: is --cam his webcam, or is this the blacked-out spine?")
    rows = np.array([f for f in faces if f is not None], dtype=np.float64)
    every = np.arange(len(faces))
    return np.stack([np.interp(every, seen, rows[:, c]) for c in range(3)], axis=1)


def smooth(values: Floats, sigma: float) -> Floats:
    """A Gaussian average over time; the ends are held."""
    reach = max(1, round(3 * sigma))
    weights = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma) ** 2)
    return np.convolve(np.pad(values, reach, mode="edge"), weights / weights.sum(), mode="valid")


def square_side(track: Floats, cam: tuple[int, int]) -> float:
    """The square's side in webcam pixels: his face at its share of the circle, never more than the webcam holds."""
    return min(float(np.median(track[:, 2])) / FACE_SHARE, *map(float, cam))


def follow(track: Floats, side: float, cam: tuple[int, int], fps: float) -> Floats:
    """The square's top left corner (x, y) on every frame. It is held inside the webcam BEFORE the smoothing, so it eases to
    a stop at the edge."""
    room = MAX_STRETCH * side
    wanted = [track[:, 0] - side / 2, track[:, 1] - side * FACE_Y]
    return np.stack([smooth(np.clip(c, -room, size - side + room), SMOOTH_S * fps) for c, size in zip(wanted, cam, strict=True)], axis=1)


def swing(track: Floats, corners: Floats, side: float) -> tuple[float, float]:
    """How far his face travels sideways, as a share of the circle: (if the circle stood still, as it follows him)."""
    inside = track[:, 0] - corners[:, 0]
    return float(np.ptp(track[:, 0]) / side), float(np.ptp(inside) / side)


def cut_off(track: Floats, corners: Floats, side: float) -> list[int]:
    """The frames where the circle's edge would cut his face (its sides, at the height of its middle)."""
    middle = corners + side / 2
    dx, dy = np.abs(track[:, 0] - middle[:, 0]) + track[:, 2] / 2, np.abs(track[:, 1] - middle[:, 1])
    return np.flatnonzero(np.hypot(dx, dy) > side / 2).tolist()

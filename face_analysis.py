"""Face analysis module for AI Smart Interview Coach.

Provides a single FaceAnalyzer class used by realtime_engine. The class
accepts `analyze_every_n_frames` and exposes `analyze_frame` which returns
(emotion_label, emotion_score, eye_contact_score).
"""

import logging
from typing import Tuple, Optional

import cv2
import mediapipe as mp
import numpy as np

"""Face analysis module for AI Smart Interview Coach.

Provides a single FaceAnalyzer class used by realtime_engine. The class
accepts `analyze_every_n_frames` and exposes `analyze_frame` which returns
(emotion_label, emotion_score, eye_contact_score).
"""

import logging
from typing import Tuple

import cv2
import mediapipe as mp
import numpy as np

logger = logging.getLogger(__name__)

try:
    # Import DeepFace lazily; some environments may not have it or may not
    # want to pay the cost at module import time. We import here and guard
    # calls that need it.
    from deepface import DeepFace  # type: ignore
except Exception:
    DeepFace = None  # type: ignore


class FaceAnalyzer:
    """Analyze frames for emotion and eye contact.

    Parameters
    ----------
    analyze_every_n_frames: int
        Run the heavy emotion detector once every N frames. Eye-contact is
        computed on every frame when the face-mesh API is available.
    """

    def __init__(self, analyze_every_n_frames: int = 3):
        self._frame_count = 0
        self._n = max(1, int(analyze_every_n_frames))

        """Face analysis module for AI Smart Interview Coach.

        Provides a single FaceAnalyzer class used by realtime_engine. The class
        accepts `analyze_every_n_frames` and exposes `analyze_frame` which returns
        (emotion_label, emotion_score, eye_contact_score).
        """

        import logging
        from typing import Tuple

        import cv2
        import mediapipe as mp
        import numpy as np

        logger = logging.getLogger(__name__)

        try:
            # Import DeepFace lazily; some environments may not have it or may not
            # want to pay the cost at module import time. We import here and guard
            # calls that need it.
            from deepface import DeepFace  # type: ignore
        except Exception:
            DeepFace = None  # type: ignore


        class FaceAnalyzer:
            """Analyze frames for emotion and eye contact.

            Parameters
            ----------
            analyze_every_n_frames: int
                Run the heavy emotion detector once every N frames. Eye-contact is
                computed on every frame when the face-mesh API is available.
            """

            def __init__(self, analyze_every_n_frames: int = 3):
                self._frame_count = 0
                self._n = max(1, int(analyze_every_n_frames))

                # mediapipe API changed across versions. Older versions expose
                # `mp.solutions.face_mesh`; some newer distributions have a
                # different surface (e.g., only `mediapipe.tasks`). Detect at
                # runtime and degrade gracefully when face mesh isn't available.
                self.has_face_mesh = False
                self.face_mesh = None
                try:
                    if hasattr(mp, "solutions") and hasattr(mp.solutions, "face_mesh"):
                        self.mp_face_mesh = mp.solutions.face_mesh
                        self.face_mesh = self.mp_face_mesh.FaceMesh(
                            static_image_mode=False,
                            max_num_faces=1,
                            refine_landmarks=True,
                            min_detection_confidence=0.5,
                            min_tracking_confidence=0.5,
                        )
                        self.has_face_mesh = True
                    else:
                        # No face_mesh available in this mediapipe build; continue
                        # with emotion detection only and return a neutral eye score.
                        logger.warning("mediapipe.solutions.face_mesh not available; eye-contact disabled")
                        self.has_face_mesh = False
                except Exception:
                    logger.exception("Failed to initialize mediapipe FaceMesh; disabling face-mesh features")
                    self.has_face_mesh = False

            def _detect_emotion(self, frame: np.ndarray) -> Tuple[str, float]:
                if DeepFace is None:
                    return "neutral", 0.0
                try:
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    result = DeepFace.analyze(rgb, actions=["emotion"], enforce_detection=False)
                    if isinstance(result, list):
                        result = result[0]
                    dominant = result.get("dominant_emotion", "neutral")
                    emotions = result.get("emotion", {})
                    score = float(emotions.get(dominant, 0.0)) / 100.0 if emotions else 0.0
                    return dominant, float(np.clip(score, 0.0, 1.0))
                except Exception:
                    logger.exception("Emotion detection failed")
                    return "neutral", 0.0

            def _eye_contact_score(self, frame: np.ndarray) -> float:
                # If face mesh isn't available, return a safe default instead of
                # raising an exception at import/runtime.
                if not self.has_face_mesh or self.face_mesh is None:
                    return 0.0

                try:
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    results = self.face_mesh.process(rgb)
                    if not results or not getattr(results, "multi_face_landmarks", None):
                        return 0.0

                    lm = results.multi_face_landmarks[0]
                    h, w, _ = frame.shape

                    def to_xy(i: int) -> np.ndarray:
                        p = lm.landmark[i]
                        return np.array([p.x * w, p.y * h])

                    left_iris = to_xy(468) if len(lm.landmark) > 468 else None
                    right_iris = to_xy(473) if len(lm.landmark) > 473 else None

                    left_outer = to_xy(33)
                    left_inner = to_xy(133)
                    right_inner = to_xy(362)
                    right_outer = to_xy(263)

                    scores = []
                    for iris, outer, inner in ((left_iris, left_outer, left_inner), (right_iris, right_inner, right_outer)):
                        if iris is None:
                            continue
                        denom = np.linalg.norm(outer - inner)
                        denom = denom if denom > 1e-6 else 1.0
                        pos = np.linalg.norm(iris - ((outer + inner) / 2.0)) / denom
                        score = max(0.0, 1.0 - pos)
                        scores.append(score)

                    if not scores:
                        return 0.0
                    return float(np.clip(np.mean(scores), 0.0, 1.0))
                except Exception:
                    logger.exception("Eye contact detection failed")
                    return 0.0

            def analyze_frame(self, frame: np.ndarray) -> Tuple[str, float, float]:
                """Analyze a BGR frame and return (emotion_label, emotion_score, eye_contact_score)."""
                self._frame_count += 1
                try:
                    eye_contact = self._eye_contact_score(frame)
                    if self._frame_count % self._n == 0:
                        emotion_label, emotion_score = self._detect_emotion(frame)
                    else:
                        emotion_label, emotion_score = "unknown", 0.0
                    return emotion_label, float(emotion_score), float(eye_contact)
                except Exception:
                    logger.exception("analyze_frame failed")
                    return "neutral", 0.0, 0.0


        if __name__ == "__main__":
            fa = FaceAnalyzer(analyze_every_n_frames=5)
            cap = cv2.VideoCapture(0)
            try:
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    emo, emo_s, eye = fa.analyze_frame(frame)
                    cv2.putText(frame, f"{emo}:{emo_s:.2f} eye:{eye:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    cv2.imshow("FaceAnalyzer", frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
            finally:
                cap.release()
                cv2.destroyAllWindows()

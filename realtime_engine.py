import threading
import time
import logging
import cv2
import numpy as np
from typing import Dict
from collections import deque

from face_analysis import FaceAnalyzer
from speech_analysis import SpeechAnalyzer
from nlp_model import NLPModel
from scoring import Scorer

logger = logging.getLogger(__name__)


class RealTimeEngine:
    def __init__(self, analyze_every_n_frames: int = 3, audio_rate: int = 16000, audio_chunk_seconds: int = 3):
        self.face = FaceAnalyzer(analyze_every_n_frames=analyze_every_n_frames)
        self.speech = SpeechAnalyzer()
        self.nlp = NLPModel()
        self.scorer = Scorer()

        self._video_thread = None
        self._audio_thread = None
        self._running = threading.Event()
        self._metrics_lock = threading.Lock()
        self._metrics = {
            "face_emotion_score": 0.0,
            "eye_contact_score": 0.0,
            "speech_emotion_score": 0.0,
            "clarity_score": 0.0,
            "tone_score": 0.0,
            "professionalism_score": 0.0,
            "filler_count": 0,
            "transcript": "",
        }

        self._score_history = deque(maxlen=300)

        self.audio_rate = audio_rate
        self.audio_chunk_seconds = audio_chunk_seconds

    def _video_loop(self, cam_index: int = 0):
        cap = cv2.VideoCapture(cam_index)
        try:
            while self._running.is_set():
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.1)
                    continue
                emo_label, emo_score, eye_score = self.face.analyze_frame(frame)
                with self._metrics_lock:
                    self._metrics["face_emotion_score"] = emo_score
                    self._metrics["eye_contact_score"] = eye_score
                    self._metrics["emotion_label"] = emo_label
                time.sleep(0.01)
        except Exception as e:
            logger.exception("Video loop error: %s", e)
        finally:
            cap.release()

    def _audio_loop(self):
        import sounddevice as sd

        try:
            while self._running.is_set():
                duration = self.audio_chunk_seconds
                rec = sd.rec(int(duration * self.audio_rate), samplerate=self.audio_rate, channels=1, dtype='float32')
                sd.wait()
                rec = rec.flatten()
                res = self.speech.analyze_audio_chunk(rec, self.audio_rate)
                # update metrics
                with self._metrics_lock:
                    self._metrics["speech_emotion_score"] = res.get("speech_emotion_score", 0.0)
                    self._metrics["clarity_score"] = res.get("clarity_score", 0.0)
                    self._metrics["filler_count"] = self._metrics.get("filler_count", 0) + int(res.get("filler_count", 0))
                    # append transcript
                    existing = self._metrics.get("transcript", "")
                    newt = res.get("transcript", "")
                    self._metrics["transcript"] = (existing + " " + newt).strip()
                    # update NLP scores from transcript
                    nlp_res = self.nlp.analyze_text(self._metrics["transcript"])
                    self._metrics["tone_score"] = nlp_res.get("tone_score", 0.0)
                    self._metrics["professionalism_score"] = nlp_res.get("professionalism_score", 0.0)

                # compute fused score and store
                fused = self.scorer.fuse(self._metrics)
                with self._metrics_lock:
                    self._metrics.update(fused)
                self._score_history.append(fused.get("final_confidence_score", 0.0))

        except Exception as e:
            logger.exception("Audio loop error: %s", e)

    def start_realtime_analysis(self, cam_index: int = 0):
        if self._running.is_set():
            return
        logger.info("Starting realtime analysis")
        self._running.set()
        self._video_thread = threading.Thread(target=self._video_loop, args=(cam_index,), daemon=True)
        self._audio_thread = threading.Thread(target=self._audio_loop, daemon=True)
        self._video_thread.start()
        self._audio_thread.start()

    def stop_realtime_analysis(self):
        if not self._running.is_set():
            return
        logger.info("Stopping realtime analysis")
        self._running.clear()
        if self._video_thread:
            self._video_thread.join(timeout=2)
        if self._audio_thread:
            self._audio_thread.join(timeout=2)

    def get_current_score(self) -> Dict:
        with self._metrics_lock:
            return {
                "final_confidence_score": self._metrics.get("final_confidence_score", 0.0),
                "level": self._metrics.get("level", "Low")
            }

    def get_live_metrics(self) -> Dict:
        with self._metrics_lock:
            return dict(self._metrics)


engine_singleton = RealTimeEngine()

def start_realtime_analysis():
    engine_singleton.start_realtime_analysis()

def stop_realtime_analysis():
    engine_singleton.stop_realtime_analysis()

def get_current_score():
    return engine_singleton.get_current_score()

def get_live_metrics():
    return engine_singleton.get_live_metrics()


if __name__ == "__main__":
    start_realtime_analysis()
    try:
        while True:
            time.sleep(2)
            print(get_live_metrics())
    except KeyboardInterrupt:
        stop_realtime_analysis()

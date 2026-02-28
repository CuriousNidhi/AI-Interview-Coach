import logging
from collections import deque
from typing import Dict
import numpy as np
from config import WEIGHTS, SMOOTHING_WINDOW, SCORE_THRESHOLDS

logger = logging.getLogger(__name__)


class Scorer:
    def __init__(self):
        self.weights = WEIGHTS
        self.window = SMOOTHING_WINDOW
        self.recent = deque(maxlen=self.window)

    def fuse(self, metrics: Dict) -> Dict:
        """Fuse metrics dict into final confidence score and level.

        metrics expected keys: face_emotion_score, eye_contact_score, speech_emotion_score,
        clarity_score, tone_score, professionalism_score, filler_count
        """
        try:
            fe = float(metrics.get("face_emotion_score", 0.0))
            eye = float(metrics.get("eye_contact_score", 0.0))
            se = float(metrics.get("speech_emotion_score", 0.0))
            cl = float(metrics.get("clarity_score", 0.0))
            tone = float(metrics.get("tone_score", 0.0))
            prof = float(metrics.get("professionalism_score", 0.0))
            fillers = float(metrics.get("filler_count", 0.0))

            # apply filler penalty
            filler_penalty = max(0.0, 1.0 - 0.05 * fillers)

            score = (
                self.weights.get("face_emotion_score", 0.15) * fe +
                self.weights.get("eye_contact_score", 0.15) * eye +
                self.weights.get("speech_emotion_score", 0.15) * se +
                self.weights.get("clarity_score", 0.15) * cl +
                self.weights.get("tone_score", 0.2) * tone +
                self.weights.get("professionalism_score", 0.2) * prof
            ) * filler_penalty

            # map to 0-100
            final = float(np.clip(score * 100.0, 0.0, 100.0))

            # smoothing
            self.recent.append(final)
            smoothed = float(np.mean(list(self.recent))) if len(self.recent) > 0 else final

            # level
            if smoothed >= SCORE_THRESHOLDS.get("high", 70):
                level = "High"
            elif smoothed >= SCORE_THRESHOLDS.get("medium", 40):
                level = "Medium"
            else:
                level = "Low"

            return {
                "final_confidence_score": round(smoothed, 2),
                "raw_score": round(final, 2),
                "level": level
            }
        except Exception as e:
            logger.exception("Fusion scoring failed: %s", e)
            return {"final_confidence_score": 0.0, "raw_score": 0.0, "level": "Low"}


if __name__ == "__main__":
    sc = Scorer()
    sample = {
        "face_emotion_score": 0.6,
        "eye_contact_score": 0.7,
        "speech_emotion_score": 0.5,
        "clarity_score": 0.8,
        "tone_score": 0.6,
        "professionalism_score": 0.6,
        "filler_count": 1
    }
    print(sc.fuse(sample))
"""
Confidence Scoring Engine - AI Smart Interview Coach
Combines facial emotion score, eye contact score, filler word penalty,
speech emotion score, clarity score.
Outputs: final confidence score (0-100), level (Low/Medium/High), suggestions list.
"""

from typing import List, Dict, Any

from config import (
    FILLER_WORD_PENALTIES,
    FILLER_THRESHOLDS,
    PERFORMANCE_LEVEL_THRESHOLDS,
)


class ConfidenceScorer:
    """Compute confidence score and improvement suggestions from analysis results."""

    def __init__(self) -> None:
        pass

    def _filler_penalty(self, filler_count: int) -> int:
        """Map filler count to penalty/bonus from config."""
        if filler_count <= FILLER_THRESHOLDS[0]:
            return FILLER_WORD_PENALTIES["excellent"]
        if filler_count <= FILLER_THRESHOLDS[1]:
            return FILLER_WORD_PENALTIES["good"]
        if filler_count <= FILLER_THRESHOLDS[2]:
            return FILLER_WORD_PENALTIES["fair"]
        if filler_count <= FILLER_THRESHOLDS[3]:
            return FILLER_WORD_PENALTIES["poor"]
        return FILLER_WORD_PENALTIES["very_poor"]

    def _level(self, score: float) -> str:
        """Return Low, Medium, or High from PERFORMANCE_LEVEL_THRESHOLDS."""
        if score >= PERFORMANCE_LEVEL_THRESHOLDS["High"]:
            return "High"
        if score >= PERFORMANCE_LEVEL_THRESHOLDS["Medium"]:
            return "Medium"
        return "Low"

    def calculate_confidence(
        self,
        emotion_score: int,
        eye_contact_score: float,
        filler_count: int,
        speech_emotion_score: int,
        clarity_score: int,
    ) -> Dict[str, Any]:
        """
        Combine all component scores into final confidence (0-100) and level.
        Returns dict: score, level (Low/Medium/High), breakdown, feedback message.
        """
        base = 100
        filler_penalty = self._filler_penalty(filler_count)

        total = (
            base
            + emotion_score
            + eye_contact_score
            + filler_penalty
            + speech_emotion_score
            + clarity_score
        )
        final_score = max(0.0, min(100.0, total))
        level = self._level(final_score)

        breakdown = {
            "emotion_score": emotion_score,
            "eye_contact_score": round(eye_contact_score, 1),
            "filler_word_score": filler_penalty,
            "speech_emotion_score": speech_emotion_score,
            "clarity_score": clarity_score,
        }

        if level == "High":
            feedback = "Strong interview presence. You showed confidence, clear speech, and good eye contact."
        elif level == "Medium":
            feedback = "Good base. Focus on reducing filler words and maintaining eye contact to improve further."
        else:
            feedback = "Practice more: work on eye contact, speaking clearly, and reducing filler words."

        return {
            "score": round(final_score, 1),
            "level": level,
            "breakdown": breakdown,
            "feedback": feedback,
        }

    def get_suggestions(
        self,
        emotion: str,
        emotion_score: int,
        eye_contact_score: float,
        filler_count: int,
        speech_emotion: str,
        speech_emotion_score: int,
        clarity_score: int,
    ) -> List[str]:
        """Return personalized improvement suggestions list."""
        suggestions: List[str] = []

        if emotion_score < 0:
            suggestions.append("Practice relaxation before interviews to reduce nervous or negative expressions.")
        if eye_contact_score < 0:
            suggestions.append("Look at the camera lens when speaking to improve eye contact.")
        if filler_count > 2:
            suggestions.append("Replace fillers ('um', 'uh', 'like') with short pauses.")
        if speech_emotion_score < 0:
            suggestions.append("Speak in a steady, confident tone; warm up your voice before starting.")
        if clarity_score < 0:
            suggestions.append("Give fuller answers; aim for at least a few clear sentences per question.")

        if not suggestions:
            suggestions.append("Keep up the good habits and practice regularly to stay sharp.")

        return suggestions


def calculate_confidence(
    emotion_score: int,
    eye_contact_score: float,
    filler_count: int,
    speech_emotion_score: int,
    clarity_score: int,
) -> Dict[str, Any]:
    """Convenience function using default scorer."""
    scorer = ConfidenceScorer()
    return scorer.calculate_confidence(
        emotion_score=emotion_score,
        eye_contact_score=eye_contact_score,
        filler_count=filler_count,
        speech_emotion_score=speech_emotion_score,
        clarity_score=clarity_score,
    )


if __name__ == "__main__":
    scorer = ConfidenceScorer()
    r = scorer.calculate_confidence(
        emotion_score=5,
        eye_contact_score=8.0,
        filler_count=1,
        speech_emotion_score=10,
        clarity_score=0,
    )
    print("Score:", r["score"], "Level:", r["level"])
    print("Breakdown:", r["breakdown"])
    print("Suggestions:", scorer.get_suggestions("neutral", 5, 8.0, 1, "confident", 10, 0))

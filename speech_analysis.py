import logging
import numpy as np
import librosa
import speech_recognition as sr
import sounddevice as sd
from typing import Dict, Tuple
from collections import deque

logger = logging.getLogger(__name__)


FILLER_WORDS = ["um", "uh", "like", "basically", "you know", "so"]


class SpeechAnalyzer:
    """Record audio chunks and analyze them for MFCC, pitch, energy, tempo, fillers and transcript.

    Methods
    -------
    analyze_audio_chunk(audio: np.ndarray, sr: int) -> dict
    """

    def __init__(self):
        self.recognizer = sr.Recognizer()

    def _to_int16(self, audio: np.ndarray) -> bytes:
        # convert float32 in [-1,1] to int16 bytes
        try:
            if audio.dtype != np.float32 and audio.dtype != np.float64:
                audio = audio.astype(np.float32)
            clipped = np.clip(audio, -1.0, 1.0)
            int16 = (clipped * 32767).astype(np.int16)
            return int16.tobytes()
        except Exception as e:
            logger.exception("_to_int16 failed: %s", e)
            return b""

    def analyze_audio_chunk(self, audio: np.ndarray, sr_rate: int) -> Dict:
        """Analyze a chunk of audio samples (1D numpy array) and return features and transcript."""
        try:
            if audio.size == 0:
                return {
                    "mfcc": [],
                    "pitch": 0.0,
                    "energy": 0.0,
                    "tempo": 0.0,
                    "filler_count": 0,
                    "transcript": ""
                }

            # mono
            if audio.ndim > 1:
                audio = np.mean(audio, axis=1)

            # MFCC
            mfcc = librosa.feature.mfcc(y=audio.astype(float), sr=sr_rate, n_mfcc=13)
            mfcc_mean = np.mean(mfcc, axis=1).tolist()

            # energy (RMS)
            energy = float(np.mean(librosa.feature.rms(y=audio)))

            # tempo
            try:
                tempo, _ = librosa.beat.beat_track(y=audio, sr=sr_rate)
            except Exception:
                tempo = 0.0

            # pitch estimate via YIN
            try:
                f0 = librosa.yin(audio, fmin=75, fmax=600, sr=sr_rate)
                f0 = f0[~np.isnan(f0)]
                pitch = float(np.median(f0)) if f0.size > 0 else 0.0
            except Exception:
                pitch = 0.0

            # speech recognition for transcript
            transcript = ""
            filler_count = 0
            try:
                audio_bytes = self._to_int16(audio)
                audio_data = sr.AudioData(audio_bytes, sr_rate, 2)
                transcript = self.recognizer.recognize_google(audio_data, show_all=False)
                # basic filler count
                txt = transcript.lower()
                for fw in FILLER_WORDS:
                    filler_count += txt.split().count(fw)
            except sr.UnknownValueError:
                transcript = ""
            except Exception as e:
                logger.exception("transcription failed: %s", e)

            # speech_emotion_score heuristic: combine energy and pitch variance
            speech_emotion_score = float(min(1.0, (abs(pitch) / 300.0) + energy))
            clarity_score = float(max(0.0, min(1.0, 1.0 - (filler_count * 0.05))))

            return {
                "mfcc": mfcc_mean,
                "pitch": float(pitch),
                "energy": float(energy),
                "tempo": float(tempo),
                "filler_count": int(filler_count),
                "transcript": transcript,
                "speech_emotion_score": speech_emotion_score,
                "clarity_score": clarity_score,
            }

        except Exception as e:
            logger.exception("analyze_audio_chunk failed: %s", e)
            return {
                "mfcc": [],
                "pitch": 0.0,
                "energy": 0.0,
                "tempo": 0.0,
                "filler_count": 0,
                "transcript": "",
                "speech_emotion_score": 0.0,
                "clarity_score": 0.0,
            }


if __name__ == "__main__":
    # quick local test recording 3 seconds
    sa = SpeechAnalyzer()
    try:
        print("Recording 3 seconds (mono)...")
        rec = sd.rec(int(3 * 16000), samplerate=16000, channels=1, dtype='float32')
        sd.wait()
        rec = rec.flatten()
        res = sa.analyze_audio_chunk(rec, 16000)
        print(res)
    except Exception as e:
        print("Quick test failed:", e)
"""
Speech Analysis Module - AI Smart Interview Coach
Records audio from mic, speech-to-text (Google), filler word detection,
audio features (pitch, energy, tempo), speech emotion, clarity score.
Returns: transcript, filler_count, speech_emotion_score, clarity_score.
"""

import os
import warnings
from typing import Dict, Any, Tuple

import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write as wav_write
import speech_recognition as sr
import librosa

from config import (
    AUDIO_CONFIG,
    FILLER_WORDS,
    PATHS,
    SPEECH_EMOTION_CONFIG,
    SPEECH_EMOTION_WEIGHTS,
    CLARITY_WEIGHTS,
    CLARITY_WORD_THRESHOLDS,
    ERROR_MESSAGES,
)

warnings.filterwarnings("ignore")


class SpeechAnalyzer:
    """Record audio, transcribe, detect fillers, extract features, compute speech emotion and clarity scores."""

    def __init__(self) -> None:
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = AUDIO_CONFIG["energy_threshold"]
        self.recognizer.dynamic_energy_threshold = AUDIO_CONFIG["dynamic_energy_threshold"]

    def analyze_audio_chunk(self, audio: np.ndarray, sr_rate: int) -> Dict:
        """Compatibility method used by realtime_engine: analyze raw audio samples.

        Parameters
        ----------
        audio: np.ndarray
            1D float32 array with values in [-1,1]
        sr_rate: int
            sample rate of the audio

        Returns a dict similar to run_analysis outputs but for the provided chunk.
        """
        try:
            if audio is None or audio.size == 0:
                return {
                    "mfcc": [],
                    "pitch": 0.0,
                    "energy": 0.0,
                    "tempo": 0.0,
                    "filler_count": 0,
                    "transcript": "",
                    "speech_emotion_score": 0.0,
                    "clarity_score": 0.0,
                }

            # ensure mono 1D
            if audio.ndim > 1:
                audio_mono = np.mean(audio, axis=1)
            else:
                audio_mono = audio

            # MFCC
            try:
                mfcc = librosa.feature.mfcc(y=audio_mono.astype(float), sr=sr_rate, n_mfcc=13)
                mfcc_mean = np.mean(mfcc, axis=1).tolist()
            except Exception:
                mfcc_mean = []

            # energy (RMS)
            try:
                energy = float(np.mean(librosa.feature.rms(y=audio_mono)))
            except Exception:
                energy = 0.0

            # tempo
            try:
                tempo, _ = librosa.beat.beat_track(y=audio_mono, sr=sr_rate)
            except Exception:
                tempo = 0.0

            # pitch via yin
            try:
                f0 = librosa.yin(audio_mono, fmin=75, fmax=600, sr=sr_rate)
                f0 = f0[~np.isnan(f0)]
                pitch = float(np.median(f0)) if f0.size > 0 else 0.0
            except Exception:
                pitch = 0.0

            # transcription
            transcript = ""
            filler_count = 0
            try:
                # convert float32 [-1,1] to int16 bytes for SpeechRecognition
                clipped = np.clip(audio_mono, -1.0, 1.0)
                int16 = (clipped * 32767).astype(np.int16)
                audio_bytes = int16.tobytes()
                audio_data = sr.AudioData(audio_bytes, sr_rate, 2)
                transcript = self.recognizer.recognize_google(audio_data, show_all=False)
                txt = transcript.lower()
                for fw in FILLER_WORDS:
                    filler_count += txt.split().count(fw)
            except sr.UnknownValueError:
                transcript = ""
            except Exception:
                transcript = ""

            # speech_emotion_score heuristic
            speech_emotion_score = float(min(1.0, (abs(pitch) / 300.0) + energy))
            clarity_score = float(max(0.0, min(1.0, 1.0 - (filler_count * 0.05))))

            return {
                "mfcc": mfcc_mean,
                "pitch": float(pitch),
                "energy": float(energy),
                "tempo": float(tempo),
                "filler_count": int(filler_count),
                "transcript": transcript,
                "speech_emotion_score": speech_emotion_score,
                "clarity_score": clarity_score,
            }
        except Exception:
            logger.exception("analyze_audio_chunk failed")
            return {
                "mfcc": [],
                "pitch": 0.0,
                "energy": 0.0,
                "tempo": 0.0,
                "filler_count": 0,
                "transcript": "",
                "speech_emotion_score": 0.0,
                "clarity_score": 0.0,
            }

    def record_audio(
        self,
        duration: int,
        sample_rate: int = 44100,
        output_file: str = None,
    ) -> str:
        """Record from microphone and save as WAV. Returns path to file."""
        if output_file is None:
            output_file = PATHS["audio_output"]
        sr_val = sample_rate or AUDIO_CONFIG["sample_rate"]
        rec = sd.rec(
            int(duration * sr_val),
            samplerate=sr_val,
            channels=AUDIO_CONFIG["channels"],
            dtype="float32",
        )
        sd.wait()
        rec_int16 = (rec * 32767).astype(np.int16)
        wav_write(output_file, sr_val, rec_int16)
        return output_file

    def speech_to_text(self, audio_file: str) -> str:
        """Convert speech to text using Google Speech Recognition API."""
        if not os.path.exists(audio_file):
            raise FileNotFoundError(ERROR_MESSAGES["audio_file_not_found"])
        with sr.AudioFile(audio_file) as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = self.recognizer.record(source)
        try:
            return self.recognizer.recognize_google(audio)
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            return ""

    def detect_filler_words(self, text: str) -> Tuple[int, list]:
        """Use config FILLER_WORDS only. Returns (count, list of detected fillers)."""
        if not text or not text.strip():
            return 0, []
        text_lower = text.lower()
        detected = []
        # Multi-word first to avoid double-counting
        for phrase in FILLER_WORDS:
            if " " in phrase:
                n = text_lower.count(phrase)
                for _ in range(n):
                    detected.append(phrase)
        words = [w.strip(".,!?;:()[]{}\"'") for w in text_lower.split()]
        for w in words:
            if w in FILLER_WORDS:
                detected.append(w)
        return len(detected), detected

    def extract_audio_features(self, audio_file: str) -> Dict[str, float]:
        """Extract pitch (mean), energy (rms), tempo. Returns dict with pitch, energy, tempo."""
        try:
            y, sr = librosa.load(audio_file, sr=None)
            # Pitch
            pitches, mags = librosa.piptrack(y=y, sr=sr)
            pitch_vals = pitches[pitches > 0]
            pitch_mean = float(np.mean(pitch_vals)) if pitch_vals.size else 0.0
            # Energy
            rms = librosa.feature.rms(y=y)[0]
            energy = float(np.mean(rms))
            # Tempo
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            tempo_val = float(tempo) if np.isscalar(tempo) else float(tempo[0]) if len(tempo) else 0.0
            return {"pitch": pitch_mean, "energy": energy, "tempo": tempo_val}
        except Exception:
            return {"pitch": 0.0, "energy": 0.0, "tempo": 0.0}

    def estimate_speech_emotion(self, features: Dict[str, float]) -> str:
        """Estimate emotion from pitch, energy, and optionally ZCR. Returns confident/neutral/nervous/anxious."""
        pitch = features.get("pitch", 0)
        energy = features.get("energy", 0)
        try:
            y, sr = librosa.load(PATHS["audio_output"], sr=None)
            zcr = float(np.mean(librosa.feature.zero_crossing_rate(y)[0]))
        except Exception:
            zcr = 0.0
        if pitch >= SPEECH_EMOTION_CONFIG["confident_pitch_threshold"] and energy >= SPEECH_EMOTION_CONFIG["confident_energy_threshold"]:
            return "confident"
        if pitch <= SPEECH_EMOTION_CONFIG["nervous_pitch_threshold"] and energy <= SPEECH_EMOTION_CONFIG["nervous_energy_threshold"]:
            return "nervous"
        if zcr >= SPEECH_EMOTION_CONFIG["anxious_zcr_threshold"]:
            return "anxious"
        return "neutral"

    def clarity_score_from_word_count(self, word_count: int) -> int:
        """Return clarity score (points) from config CLARITY_WEIGHTS and CLARITY_WORD_THRESHOLDS."""
        if word_count < 1:
            return CLARITY_WEIGHTS["very_short"]
        if word_count < CLARITY_WORD_THRESHOLDS[1]:
            return CLARITY_WEIGHTS["short"]
        if word_count < CLARITY_WORD_THRESHOLDS[2]:
            return CLARITY_WEIGHTS["medium"]
        return CLARITY_WEIGHTS["adequate"]

    def run_analysis(
        self,
        duration: int = 10,
        audio_file: str = None,
    ) -> Dict[str, Any]:
        """
        Full pipeline: record -> transcribe -> fillers -> features -> emotion -> scores.
        Returns dict with:
          transcript, filler_count, speech_emotion_score, clarity_score,
          speech_emotion (str), audio_features (pitch, energy, tempo), detected_fillers.
        """
        audio_file = audio_file or PATHS["audio_output"]
        self.record_audio(duration=duration, output_file=audio_file)
        transcript = self.speech_to_text(audio_file)
        filler_count, detected_fillers = self.detect_filler_words(transcript)
        features = self.extract_audio_features(audio_file)
        speech_emotion = self.estimate_speech_emotion(features)
        speech_emotion_score = SPEECH_EMOTION_WEIGHTS.get(speech_emotion, 0)
        word_count = len(transcript.split()) if transcript else 0
        clarity_score = self.clarity_score_from_word_count(word_count)

        return {
            "transcript": transcript,
            "filler_count": filler_count,
            "speech_emotion_score": speech_emotion_score,
            "clarity_score": clarity_score,
            "speech_emotion": speech_emotion,
            "audio_features": features,
            "detected_fillers": detected_fillers,
        }


def record_audio(duration: int = 10, output_file: str = None) -> str:
    """Convenience: record only."""
    a = SpeechAnalyzer()
    return a.record_audio(duration=duration, output_file=output_file or PATHS["audio_output"])


def speech_to_text(audio_file: str = None) -> str:
    """Convenience: transcribe only."""
    a = SpeechAnalyzer()
    return a.speech_to_text(audio_file or PATHS["audio_output"])


def filler_detection(text: str) -> int:
    """Convenience: return filler count only."""
    a = SpeechAnalyzer()
    count, _ = a.detect_filler_words(text)
    return count


if __name__ == "__main__":
    analyzer = SpeechAnalyzer()
    out = analyzer.run_analysis(duration=5)
    print("Transcript:", out["transcript"])
    print("Filler count:", out["filler_count"])
    print("Speech emotion:", out["speech_emotion"], "-> score:", out["speech_emotion_score"])
    print("Clarity score:", out["clarity_score"])
    print("Features:", out["audio_features"])

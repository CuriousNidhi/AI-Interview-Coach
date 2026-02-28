"""Configuration for AI Smart Interview Coach

Weights, thresholds and defaults live here.
"""
from typing import Dict

# weights must sum roughly to 1.0 (they will be used as provided)
WEIGHTS: Dict[str, float] = {
    "face_emotion_score": 0.12,
    "eye_contact_score": 0.18,
    "speech_emotion_score": 0.15,
    "clarity_score": 0.15,
    "tone_score": 0.2,
    "professionalism_score": 0.2,
}

# smoothing window for moving average of scores
SMOOTHING_WINDOW = 5

# filler words list
FILLER_WORDS = ["um", "uh", "like", "basically", "you know", "so"]

# scoring thresholds
SCORE_THRESHOLDS = {
    "high": 70,
    "medium": 40,
}

# defaults
DEFAULT_ANALYSIS_DURATION_SECONDS = 60
DEFAULT_AUDIO_CHUNK_SECONDS = 3
"""
Configuration file for AI Smart Interview Coach
Stores weights, filler words, default durations, and all tunable parameters.
"""

import os
from typing import Dict, List

# ============================================================================
# DEFAULT DURATIONS (seconds)
# ============================================================================
DEFAULT_FACE_ANALYSIS_DURATION = 10
DEFAULT_SPEECH_RECORDING_DURATION = 10
MIN_ANALYSIS_DURATION = 5
MAX_ANALYSIS_DURATION = 30

# ============================================================================
# FILLER WORDS (strict list for detection)
# ============================================================================
FILLER_WORDS: List[str] = [
    "um",
    "uh",
    "like",
    "you know",
    "basically",
    "so",
]

# ============================================================================
# CAMERA CONFIGURATION
# ============================================================================
CAMERA_CONFIG: Dict = {
    "device_index": 0,
    "frame_width": 640,
    "frame_height": 480,
    "fps": 30,
    "buffer_size": 1,
}

# ============================================================================
# AUDIO CONFIGURATION
# ============================================================================
AUDIO_CONFIG: Dict = {
    "sample_rate": 44100,
    "channels": 1,
    "chunk_size": 1024,
    "duration_default": DEFAULT_SPEECH_RECORDING_DURATION,
    "energy_threshold": 4000,
    "dynamic_energy_threshold": True,
}

# ============================================================================
# DEEPFACE CONFIGURATION
# ============================================================================
DEEPFACE_CONFIG: Dict = {
    "model_name": "VGG-Face",
    "detector_backend": "opencv",
    "enforce_detection": False,
    "silent": True,
    "actions": ["emotion"],
}

# ============================================================================
# MEDIAPIPE CONFIGURATION
# ============================================================================
MEDIAPIPE_CONFIG: Dict = {
    "max_num_faces": 1,
    "refine_landmarks": True,
    "min_detection_confidence": 0.5,
    "min_tracking_confidence": 0.5,
    "static_image_mode": False,
}

# ============================================================================
# EYE CONTACT CONFIGURATION
# ============================================================================
EYE_CONTACT_CONFIG: Dict = {
    "ear_threshold": 0.2,
    "nose_x_min": 0.3,
    "nose_x_max": 0.7,
    "eye_contact_percentage_threshold": 50.0,
}

LEFT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
RIGHT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
NOSE_TIP_INDEX = 4

# ============================================================================
# SCORING WEIGHTS
# ============================================================================
# Facial emotion: points added to base score (100)
EMOTION_WEIGHTS: Dict[str, int] = {
    "happy": 10,
    "neutral": 5,
    "surprise": 3,
    "fear": -25,
    "sad": -20,
    "angry": -25,
    "disgust": -15,
}

# Eye contact: points (negative = penalty, positive = bonus)
EYE_CONTACT_MAX_BONUS = 10
EYE_CONTACT_PENALTY = -25

# Filler words: points by count
FILLER_WORD_PENALTIES: Dict[str, int] = {
    "excellent": 5,   # 0 fillers
    "good": 0,        # 1-2 fillers
    "fair": -10,      # 3-5 fillers
    "poor": -20,      # 6-10 fillers
    "very_poor": -30, # >10 fillers
}
FILLER_THRESHOLDS = (0, 2, 5, 10)  # (excellent_max, good_max, fair_max, poor_max)

# Speech emotion: points
SPEECH_EMOTION_WEIGHTS: Dict[str, int] = {
    "confident": 10,
    "neutral": 5,
    "nervous": -20,
    "anxious": -25,
}

# Clarity (transcript length): points
CLARITY_WEIGHTS: Dict[str, int] = {
    "very_short": -15,  # 0 words
    "short": -10,       # 1-9 words
    "medium": -5,       # 10-19 words
    "adequate": 0,       # 20+ words
}
CLARITY_WORD_THRESHOLDS = (0, 10, 20)  # short: <10, medium: <20, adequate: >=20

# Performance levels: Low / Medium / High (score thresholds)
PERFORMANCE_LEVEL_THRESHOLDS: Dict[str, int] = {
    "High": 70,    # score >= 70 -> High
    "Medium": 40,  # 40 <= score < 70 -> Medium
    "Low": 0,      # score < 40 -> Low
}

# ============================================================================
# SPEECH EMOTION (audio feature thresholds)
# ============================================================================
SPEECH_EMOTION_CONFIG: Dict = {
    "confident_pitch_threshold": 200,
    "confident_energy_threshold": 0.05,
    "nervous_pitch_threshold": 150,
    "nervous_energy_threshold": 0.03,
    "anxious_zcr_threshold": 0.1,
}

# ============================================================================
# FILE PATHS
# ============================================================================
PATHS: Dict = {
    "audio_output": "voice.wav",
    "models_dir": "models",
    "logs_dir": "logs",
}

# ============================================================================
# UI CONFIG
# ============================================================================
UI_CONFIG: Dict = {
    "page_title": "AI Smart Interview Coach",
    "page_icon": "🎯",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
    "default_face_duration": DEFAULT_FACE_ANALYSIS_DURATION,
    "default_speech_duration": DEFAULT_SPEECH_RECORDING_DURATION,
    "min_duration": MIN_ANALYSIS_DURATION,
    "max_duration": MAX_ANALYSIS_DURATION,
}

# ============================================================================
# ERROR MESSAGES
# ============================================================================
ERROR_MESSAGES: Dict = {
    "camera_not_found": "Could not open webcam. Please check your camera connection.",
    "microphone_not_found": "Could not access microphone. Please check your microphone permissions.",
    "audio_file_not_found": "Audio file not found. Please record audio first.",
    "speech_recognition_failed": "Speech recognition failed. Please check your internet connection.",
    "face_detection_failed": "Face detection failed. Please ensure your face is visible and well-lit.",
    "model_load_failed": "Failed to load AI model. Please check your installation.",
}


def get_config() -> Dict:
    """Return full configuration dictionary."""
    return {
        "camera": CAMERA_CONFIG,
        "audio": AUDIO_CONFIG,
        "deepface": DEEPFACE_CONFIG,
        "mediapipe": MEDIAPIPE_CONFIG,
        "eye_contact": EYE_CONTACT_CONFIG,
        "scoring_weights": {
            "emotion": EMOTION_WEIGHTS,
            "speech_emotion": SPEECH_EMOTION_WEIGHTS,
            "filler": FILLER_WORD_PENALTIES,
            "clarity": CLARITY_WEIGHTS,
        },
        "paths": PATHS,
        "ui": UI_CONFIG,
        "errors": ERROR_MESSAGES,
    }


def ensure_directories() -> None:
    """Create required directories if they do not exist."""
    for dir_path in [PATHS["models_dir"], PATHS["logs_dir"]]:
        os.makedirs(dir_path, exist_ok=True)

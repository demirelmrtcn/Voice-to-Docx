"""
Whisper Transcription Service
Uses OpenAI Whisper for speech-to-text conversion.
"""

import os
import whisper
from typing import Optional

# FFmpeg path configuration - fallback to manual path if not in system PATH
FFMPEG_PATH = r"C:\PY\ffmpeg\bin"
if os.path.exists(FFMPEG_PATH):
    os.environ["PATH"] = FFMPEG_PATH + os.pathsep + os.environ.get("PATH", "")

# Model cache - loaded once at module import
_model = None
_model_name = None


def get_model(model_name: str = "large-v3"):
    """Load and cache the Whisper model."""
    global _model, _model_name
    
    if _model is None or _model_name != model_name:
        print(f"Loading Whisper model: {model_name}...")
        _model = whisper.load_model(model_name)
        _model_name = model_name
        print(f"Model {model_name} loaded successfully.")
    
    return _model


def format_timestamp(seconds: float) -> str:
    """Convert seconds to MM:SS or HH:MM:SS format."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def transcribe_audio(
    audio_path: str,
    model_name: str = "large-v3",
    language: Optional[str] = None
) -> dict:
    """
    Transcribe audio file using Whisper.
    
    Args:
        audio_path: Path to the audio file
        model_name: Whisper model size (tiny, base, small, medium, large)
        language: Optional language code (e.g., 'tr' for Turkish, 'en' for English)
                  If None, Whisper will auto-detect.
    
    Returns:
        dict with:
            - text: Full transcription text
            - segments: List of segments with timestamps
            - language: Detected language
    """
    model = get_model(model_name)
    
    # Transcription options
    options = {
        "verbose": False,
        "task": "transcribe",
    }
    
    if language:
        options["language"] = language
    
    # Perform transcription
    result = model.transcribe(audio_path, **options)
    
    # Extract segments with timestamps
    segments = []
    for segment in result.get("segments", []):
        segments.append({
            "start": segment["start"],
            "end": segment["end"],
            "start_formatted": format_timestamp(segment["start"]),
            "end_formatted": format_timestamp(segment["end"]),
            "text": segment["text"].strip()
        })
    
    return {
        "text": result["text"].strip(),
        "segments": segments,
        "language": result.get("language", "unknown")
    }

"""Services package for speak-to-docx."""

from .transcriber import transcribe_audio
from .docx_generator import generate_docx

__all__ = ["transcribe_audio", "generate_docx"]

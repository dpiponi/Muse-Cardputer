"""Moodler instrument-patch compiler."""
from .moodler import Error, compile_patch

MAX_CONTROLS = 16

__all__ = ["MAX_CONTROLS", "Error", "compile_patch"]

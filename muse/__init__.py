"""Muse: reusable musical rules, models, performances, and C export."""
from .composition import MusicModel, Performance, compose
from .rules import music_rule

__all__ = ["MusicModel", "Performance", "compose", "music_rule"]

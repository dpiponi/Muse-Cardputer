"""Sequenced synths against a drum kit that varies its accents and fills."""
from muse.performance import Kit

LIVE_SNARE = Kit(snare="room_snare.mood")
TOM_KIT = Kit(snare="room_snare.mood", hat="floor_tom.mood")

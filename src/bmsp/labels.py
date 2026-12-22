"""AAMI label mapping for MIT-BIH annotations (de Chazal 2004 variant)."""
from __future__ import annotations

# Primary 3-class task: N / S / V (see ticket #9). F and Q are mapped but excluded.
SYMBOL_TO_AAMI = {
    "N": "N", "L": "N", "R": "N", "e": "N", "j": "N",
    "A": "S", "a": "S", "J": "S", "S": "S",
    "V": "V", "E": "V",
    "F": "F",
    "/": "Q", "f": "Q", "Q": "Q",
    # These four codes never occur in mitdb v1.0.0; included for completeness.
    "B": "N", "r": "V", "n": "S", "?": "Q",
}
ALL_CLASSES = ("N", "S", "V", "F", "Q")
PRIMARY_CLASSES = ("N", "S", "V")
CLASS_TO_INDEX = {name: i for i, name in enumerate(PRIMARY_CLASSES)}
BEAT_SYMBOLS = frozenset(SYMBOL_TO_AAMI)

"""Correct witnessed local terminology in a private derivative, never the base archive."""
from __future__ import annotations


def localize_legacy_unit_text(units: bytes) -> bytes:
    # Anchor the unit extended tooltip string field. Both renderings
    # occupy the same byte width; metadata, rawcodes, terminators all stay put.
    old = b"utub\x03\0\0\0" + "可以治愈".encode()
    new = old.replace("治愈".encode(), "治癒".encode())
    if len(old) != len(new) or units.count(old) != 1:
        raise ValueError("original unit description boundary/witness changed")
    return units.replace(old, new, 1)

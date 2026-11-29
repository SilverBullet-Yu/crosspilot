"""Shared privacy patterns for archived human-written records."""

from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"(?<!\d)(?:\+|00)\d[\d\s().-]{7,}\d")
_DE_STREET_RE = re.compile(
    r"\b[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]*"
    r"(?:straße|strasse|str\.|weg|platz|allee|gasse|ring)\s+\d+[a-z]?\b",
    re.IGNORECASE,
)
_DE_POSTAL_CITY_RE = re.compile(
    r"\b\d{5}\s+[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]+"
    r"(?:\s+[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]+)?\b"
)
_SELF_NAME_RE = re.compile(
    r"\b(?:ich heiße|ich heisse|mein name ist)\s+"
    r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]+(?:\s+[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]+)+",
    re.IGNORECASE,
)


def contains_pii(text: str) -> bool:
    return any(
        pattern.search(text)
        for pattern in (
            _EMAIL_RE,
            _PHONE_RE,
            _DE_STREET_RE,
            _DE_POSTAL_CITY_RE,
            _SELF_NAME_RE,
        )
    )

"""Shared privacy patterns for archived human-written records."""

from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"(?<!\d)(?:\+|00)\d[\d\s().-]{7,}\d")
_CN_PHONE_RE = re.compile(r"(?<!\d)(?:1[3-9]\d{9}|0\d{2,3}-\d{7,8})(?!\d)")
_CN_ADDRESS_RE = re.compile(
    r"[\u4e00-\u9fff]{2,}(?:省|市|区|县|自治区)?"
    r"[\u4e00-\u9fff0-9]{0,20}(?:路|街|巷|号|室|栋|单元)\d*"
)
_CN_ID_RE = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")
_CN_NAME_RE = re.compile(
    r"(?:我叫|我的名字是|姓名是|联系人\s*[:：])\s*[\u4e00-\u9fff]{2,4}"
)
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
            _CN_PHONE_RE,
            _CN_ADDRESS_RE,
            _CN_ID_RE,
            _CN_NAME_RE,
            _DE_STREET_RE,
            _DE_POSTAL_CITY_RE,
            _SELF_NAME_RE,
        )
    )

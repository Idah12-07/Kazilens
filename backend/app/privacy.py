"""Remove obvious personal data before text is sent to any external service."""
import re

_PATTERNS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[email]"),
    (re.compile(r"(?<!\d)(?:\+?254|0)[\s-]?[17]\d{2}[\s-]?\d{3}[\s-]?\d{3}(?!\d)"), "[phone]"),
    (re.compile(r"(?i)\b(?:otp|pin|code)\b\W{0,3}\d{3,8}"), "[code]"),
    (re.compile(r"\b\d{7,}\b"), "[number]"),
]


def redact(text: str) -> str:
    for pattern, label in _PATTERNS:
        text = pattern.sub(label, text)
    return text

"""Removes personal data from marketing copy before it is sent to an AI model."""
import re

# Each pattern finds one kind of personal data
PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "CARD NUMBER": r"\b(?:\d[ -]?){13,16}\b",
    "PHONE": r"(?:\+44\s?7\d{3}|\b07\d{3})\s?\d{3}\s?\d{3}\b",
    "POSTCODE": r"\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b",
}


def strip_personal_data(text):
    """Returns the cleaned text and a list of what was removed."""
    removed = []
    for label, pattern in PATTERNS.items():
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        if matches:
            removed.append(f"{label} x{len(matches)}")
            text = re.sub(pattern, f"[{label} REMOVED]", text, flags=re.IGNORECASE)
    return text, removed


if __name__ == "__main__":
    sample = ("Flash sale! Email jane.doe@example.com or call 07700 900123. "
              "Visit us at HP11 2JZ. Pay with 4111 1111 1111 1111.")
    clean, removed = strip_personal_data(sample)
    print("Before: ", sample)
    print("After:  ", clean)
    print("Removed:", ", ".join(removed) or "nothing")
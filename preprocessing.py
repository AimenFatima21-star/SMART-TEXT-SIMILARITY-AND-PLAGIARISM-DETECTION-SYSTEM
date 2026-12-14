"""
preprocessing.py
Shared text normalization for both algorithms.
Member 3 owns this file; Member 1 needs the interface to stay stable.

Keep original text for display; use the normalized copy for algorithms.
"""

import re


def normalize_text(text, mode="token", case_sensitive=False,
                   remove_punctuation=False):
    """
    Normalize text consistently for both algorithms.

    Args:
        text: raw input string
        mode: "char" or "token"
        case_sensitive: if False, lowercase everything
        remove_punctuation: if True, strip punctuation (token mode default may vary)

    Returns:
        str (char mode) or list[str] (token mode)
    """
    if text is None:
        text = ""

    # Normalize line breaks and repeated whitespace
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text).strip()

    if not case_sensitive:
        text = text.lower()

    if mode == "char":
        if remove_punctuation:
            text = re.sub(r"[^\w\s]", "", text)
        # For char mode we keep spaces? Convention: keep spaces as characters
        # so word boundaries matter. Document this choice.
        return text

    # Token mode
    if remove_punctuation:
        text = re.sub(r"[^\w\s]", " ", text)
    tokens = text.split()
    return tokens


def preprocess_pair(text_a, text_b, mode="token", case_sensitive=False,
                    remove_punctuation=False):
    """Preprocess both documents with identical rules (fair comparison)."""
    a = normalize_text(text_a, mode, case_sensitive, remove_punctuation)
    b = normalize_text(text_b, mode, case_sensitive, remove_punctuation)
    return a, b
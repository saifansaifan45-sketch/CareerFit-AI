"""Text cleaning utilities for extracted document content."""

from __future__ import annotations

import re

from utils.helpers import sanitize_untrusted_text


def clean_text(raw_text: str) -> str:
    """Normalize whitespace, line endings, and bullet characters.

    Preserves paragraph structure while removing redundant blank lines
    and non-printable control characters.
    """
    if not raw_text:
        return ""

    text = sanitize_untrusted_text(raw_text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\t", " ")
    # Collapse runs of spaces/non-breaking spaces within a line
    text = re.sub(r"[ \u00a0]+", " ", text)
    # Strip trailing spaces on each line
    text = "\n".join(line.strip() for line in text.split("\n"))
    # Collapse 3+ consecutive newlines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

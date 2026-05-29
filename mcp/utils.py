"""Shared utility functions for the YouTube MCP toolkit."""
from __future__ import annotations

import re


def extract_video_id(url_or_id: str) -> str | None:
    """Extract an 11-character YouTube video ID from a URL or bare ID.

    Handles all common YouTube URL formats:
    - https://www.youtube.com/watch?v=XXXXXXXXXXX
    - https://youtu.be/XXXXXXXXXXX
    - https://www.youtube.com/embed/XXXXXXXXXXX
    - https://www.youtube.com/shorts/XXXXXXXXXXX
    - A bare 11-character video ID

    Args:
        url_or_id: A YouTube video URL or 11-character video ID string.

    Returns:
        The 11-character video ID, or None if extraction fails.
    """
    if not url_or_id:
        return None
    url_or_id = url_or_id.strip()
    # For bare IDs, require at least one digit or underscore to avoid matching plain English words
    if re.match(r'^(?=.*[0-9_])[a-zA-Z0-9_-]{11}$', url_or_id):
        return url_or_id
    pattern = r'(?:v=|/v/|youtu\.be/|/embed/|/shorts/)([a-zA-Z0-9_-]{11})'
    match = re.search(pattern, url_or_id)
    return match.group(1) if match else None


def resolve_channel_url(identifier: str) -> str:
    """Convert a channel identifier to a yt-dlp-compatible URL.

    Accepts:
    - UC* channel ID (24 chars)  → https://www.youtube.com/channel/{id}
    - @handle                    → https://www.youtube.com/@{handle}
    - bare name (no @ prefix)    → https://www.youtube.com/@{name}

    Args:
        identifier: UC* channel ID, @handle, or bare channel name/handle.

    Returns:
        A fully-qualified YouTube URL suitable for yt-dlp.
    """
    identifier = identifier.strip()
    if re.match(r'^UC[a-zA-Z0-9_-]{22}$', identifier):
        return f"https://www.youtube.com/channel/{identifier}"
    if identifier.startswith('@'):
        return f"https://www.youtube.com/{identifier}"
    return f"https://www.youtube.com/@{identifier}"

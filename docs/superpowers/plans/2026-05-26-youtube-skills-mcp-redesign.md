# YouTube Skills MCP Redesign — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Migrate the YouTube skills toolkit from a script-based architecture to a FastMCP server + Claude Code plugin, with all bugs fixed, two new channel functions, and every skill rewritten as a self-contained agent instruction.

**Architecture:** A `mcp/` directory holds all Python logic (`utils.py`, `public.py`, `auth.py`) and the FastMCP server (`server.py`). The server exposes 9 tools. Each `skills/*/SKILL.md` is a self-contained skill that instructs Claude to call the appropriate MCP tool. The project is packaged as a Claude Code plugin via `.claude-plugin/plugin.json` and `.mcp.json`.

**Tech Stack:** Python 3.10+, `yt-dlp`, `youtube-transcript-api`, `google-api-python-client`, `mcp[cli]` (FastMCP), `uv`, `pytest`

---

## Task 1: Update pyproject.toml

**Files:**
- Modify: `pyproject.toml`

- [ ] **Step 1: Update pyproject.toml**

Replace the entire file content with:

```toml
[project]
name = "youtube-skills"
version = "1.0.0"
description = "Modular YouTube agentic skills toolkit — MCP server + Claude Code plugin"
requires-python = ">=3.10"
dependencies = [
    "youtube-transcript-api",
    "yt-dlp",
    "google-api-python-client",
    "google-auth-oauthlib",
    "google-auth-httplib2",
    "mcp[cli]",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
# mcp/ is a script directory, not a distributable package.
# Explicitly set packages=[] so hatchling does NOT install it as the 'mcp'
# Python package — that name belongs to the PyPI mcp SDK.
packages = []

[dependency-groups]
dev = ["pytest"]
```

- [ ] **Step 2: Install dependencies**

```bash
cd C:/Users/wangz/project/youtube-skills
uv sync
```

Expected: no errors, `mcp` package installed alongside existing packages.

- [ ] **Step 3: Verify mcp package is available**

```bash
uv run python -c "from mcp.server.fastmcp import FastMCP; print('FastMCP OK')"
```

Expected output: `FastMCP OK`

- [ ] **Step 4: Commit**

```bash
git add pyproject.toml
git commit -m "chore: add mcp[cli] dependency, configure hatchling to not package mcp/ dir"
```

---

## Task 2: Create mcp/utils.py with tests

**Files:**
- Create: `mcp/__init__.py`
- Create: `mcp/utils.py`
- Create: `tests/__init__.py`
- Create: `tests/test_utils.py`

- [ ] **Step 1: Create mcp/__init__.py**

Create `mcp/__init__.py` with empty content:

```python
```

(Empty file — marks the directory as a Python package.)

- [ ] **Step 2: Create mcp/utils.py**

```python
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
    if re.match(r'^[a-zA-Z0-9_-]{11}$', url_or_id):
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
```

- [ ] **Step 3: Create tests/__init__.py**

Create `tests/__init__.py` — empty file.

- [ ] **Step 4: Write tests/test_utils.py**

```python
"""Unit tests for mcp/utils.py — pure functions, no network required."""
import sys
import os

# Add mcp/ to path so we can import utils directly
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'mcp'))

from utils import extract_video_id, resolve_channel_url


class TestExtractVideoId:
    def test_bare_id(self):
        assert extract_video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_watch_url(self):
        assert extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_short_url(self):
        assert extract_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_embed_url(self):
        assert extract_video_id("https://www.youtube.com/embed/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_shorts_url(self):
        assert extract_video_id("https://www.youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_url_with_extra_params(self):
        assert extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=42s") == "dQw4w9WgXcQ"

    def test_invalid_returns_none(self):
        assert extract_video_id("not-a-video") is None

    def test_empty_returns_none(self):
        assert extract_video_id("") is None

    def test_none_like_empty_string(self):
        assert extract_video_id("   ") is None


class TestResolveChannelUrl:
    def test_uc_id(self):
        uc = "UCuAXFkgsw1L7xaCfnd5JJOw"  # 24-char UC* ID
        assert resolve_channel_url(uc) == f"https://www.youtube.com/channel/{uc}"

    def test_at_handle(self):
        assert resolve_channel_url("@MrBeast") == "https://www.youtube.com/@MrBeast"

    def test_bare_name(self):
        assert resolve_channel_url("MrBeast") == "https://www.youtube.com/@MrBeast"

    def test_strips_whitespace(self):
        assert resolve_channel_url("  @MrBeast  ") == "https://www.youtube.com/@MrBeast"
```

- [ ] **Step 5: Run tests — verify they pass**

```bash
uv run pytest tests/test_utils.py -v
```

Expected: all 12 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add mcp/__init__.py mcp/utils.py tests/__init__.py tests/test_utils.py
git commit -m "feat: add mcp/utils.py with extract_video_id and resolve_channel_url"
```

---

## Task 3: Create mcp/public.py

**Files:**
- Create: `mcp/public.py`

- [ ] **Step 1: Create mcp/public.py**

```python
"""Unauthenticated YouTube tools via yt-dlp and youtube-transcript-api.

No Google API key or OAuth2 credentials required.

Functions:
    get_transcript        — raw video transcript with timestamps
    get_captions          — captions including non-speech markers
    get_subtitles         — machine-translated subtitles in target language
    search_youtube        — keyword video search
    get_channel_info      — channel metadata (name, description, subscriber count)
    get_channel_videos    — latest videos from a channel
    download_video        — download video (MP4) or audio (MP3)
"""
from __future__ import annotations

import os
from typing import Any

from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
)
import yt_dlp

from utils import extract_video_id, resolve_channel_url

_ytt_api = YouTubeTranscriptApi()


def get_transcript(video_id: str) -> list[dict[str, Any]] | str:
    """Retrieve the full text transcript of a YouTube video with timestamps.

    Args:
        video_id: A YouTube video URL or 11-character video ID.

    Returns:
        List of segments: [{"text": str, "start": float, "duration": float}].
        Error string prefixed with "Error:" on failure.
    """
    vid_id = extract_video_id(video_id)
    if not vid_id:
        return f"Error: '{video_id}' is not a valid YouTube video URL or ID."
    try:
        raw = _ytt_api.fetch(vid_id)
        return [
            {"text": s.text, "start": s.start, "duration": s.duration}
            for s in raw.snippets
        ]
    except TranscriptsDisabled:
        return f"Error: Transcripts are disabled for video '{vid_id}'."
    except NoTranscriptFound:
        return f"Error: No transcript found for video '{vid_id}'."
    except Exception as exc:
        return f"Error: {exc}"


def get_captions(video_id: str) -> list[dict[str, Any]] | str:
    """Retrieve captions including non-speech markers like [Music] and [Applause].

    Prefers auto-generated captions; falls back to manually uploaded English captions.

    Args:
        video_id: A YouTube video URL or 11-character video ID.

    Returns:
        List of segments: [{"text": str, "start": float, "duration": float}].
        Error string prefixed with "Error:" on failure.
    """
    vid_id = extract_video_id(video_id)
    if not vid_id:
        return f"Error: '{video_id}' is not a valid YouTube video URL or ID."
    try:
        transcript_list = _ytt_api.list(vid_id)
        # Prefer auto-generated captions (contain non-speech indicators)
        for transcript in transcript_list:
            if transcript.is_generated:
                data = transcript.fetch()
                return [
                    {"text": s.text, "start": s.start, "duration": s.duration}
                    for s in data.snippets
                ]
        # Fall back to manually uploaded English captions
        transcript = transcript_list.find_manually_created_transcript(["en"])
        data = transcript.fetch()
        return [
            {"text": s.text, "start": s.start, "duration": s.duration}
            for s in data.snippets
        ]
    except TranscriptsDisabled:
        return f"Error: Transcripts are disabled for video '{vid_id}'."
    except NoTranscriptFound:
        return f"Error: No captions found for video '{vid_id}'."
    except Exception as exc:
        return f"Error: {exc}"


def get_subtitles(
    video_id: str,
    target_language_code: str,
) -> list[dict[str, Any]] | str:
    """Retrieve machine-translated subtitles in the target language.

    Uses the English transcript as source (or first available if no English).

    Args:
        video_id: A YouTube video URL or 11-character video ID.
        target_language_code: BCP-47 code, e.g. "zh-Hans", "es", "fr", "ja".

    Returns:
        List of translated segments: [{"text": str, "start": float, "duration": float}].
        Error string prefixed with "Error:" on failure.
    """
    vid_id = extract_video_id(video_id)
    if not vid_id:
        return f"Error: '{video_id}' is not a valid YouTube video URL or ID."
    try:
        transcript_list = _ytt_api.list(vid_id)
        try:
            base_transcript = transcript_list.find_transcript(["en"])
        except Exception:
            base_transcript = next(iter(transcript_list))
        translated = base_transcript.translate(target_language_code)
        data = translated.fetch()
        return [
            {"text": s.text, "start": s.start, "duration": s.duration}
            for s in data.snippets
        ]
    except TranscriptsDisabled:
        return f"Error: Transcripts are disabled for video '{vid_id}'."
    except NoTranscriptFound:
        return f"Error: No transcript found for video '{vid_id}'."
    except Exception as exc:
        return f"Error: {exc}"


def search_youtube(query: str, limit: int = 5) -> list[dict[str, Any]] | str:
    """Search YouTube by keyword and return structured video results.

    Args:
        query: The search query string.
        limit: Maximum number of results (default 5).

    Returns:
        List of results: [{"id": str, "title": str, "link": str,
        "duration": str, "view_count": int|None}].
        Error string prefixed with "Error:" on failure.
    """
    try:
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            result = ydl.extract_info(f"ytsearch{limit}:{query}", download=False)
            if "entries" in result:
                return [
                    {
                        "id": e.get("id"),
                        "title": e.get("title"),
                        "link": (
                            e.get("url")
                            or f"https://www.youtube.com/watch?v={e.get('id')}"
                        ),
                        "duration": e.get("duration_string", "N/A"),
                        "view_count": e.get("view_count"),  # integer, may be None
                    }
                    for e in result["entries"][:limit]
                ]
        return "Error: No results found."
    except Exception as exc:
        return f"Error: {exc}"


def get_channel_info(identifier: str) -> dict[str, Any] | str:
    """Retrieve metadata for a YouTube channel.

    Args:
        identifier: UC* channel ID, @handle, or bare channel name.

    Returns:
        Dict: {"channel_id": str, "name": str, "description": str,
               "subscriber_count": int|None, "url": str}.
        Error string prefixed with "Error:" on failure.
    """
    url = resolve_channel_url(identifier)
    try:
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": True,
            "playlistend": 1,  # Fetch one entry to get channel metadata quickly
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        if not info:
            return f"Error: No channel found for '{identifier}'."
        return {
            "channel_id": info.get("channel_id") or info.get("id"),
            "name": (
                info.get("channel")
                or info.get("uploader")
                or info.get("title")
            ),
            "description": (info.get("description") or "")[:500],
            "subscriber_count": info.get("channel_follower_count"),  # int or None
            "url": info.get("channel_url") or url,
        }
    except Exception as exc:
        return f"Error: {exc}"


def get_channel_videos(identifier: str, limit: int = 5) -> list[dict[str, Any]] | str:
    """Retrieve the most recent public videos from a YouTube channel.

    Args:
        identifier: UC* channel ID, @handle, or bare channel name.
        limit: Maximum number of videos to return (default 5).

    Returns:
        List: [{"video_id": str, "title": str, "duration": str}].
        Error string prefixed with "Error:" on failure.
    """
    url = resolve_channel_url(identifier)
    try:
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": True,
            "playlistend": limit,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        if not info or not info.get("entries"):
            return f"Error: No videos found for '{identifier}'."
        return [
            {
                "video_id": e.get("id"),
                "title": e.get("title"),
                "duration": e.get("duration_string") or str(e.get("duration", "N/A")),
            }
            for e in info["entries"]
            if e  # entries list can contain None placeholders
        ]
    except Exception as exc:
        return f"Error: {exc}"


def download_video(url: str, format: str = "video") -> str:
    """Download a YouTube video or extract audio to ./downloads/.

    Args:
        url: Full YouTube video URL.
        format: "video" for MP4 best quality (default), or "audio" for MP3 at
                192 kbps (requires FFmpeg).

    Returns:
        Absolute path to the downloaded file, or error string on failure.
    """
    downloads_dir = os.path.abspath("./downloads")
    os.makedirs(downloads_dir, exist_ok=True)
    downloaded_paths: list[str] = []

    def _progress_hook(d: dict[str, Any]) -> None:
        if d.get("status") == "finished" and d.get("filename"):
            downloaded_paths.append(d["filename"])

    ydl_opts: dict[str, Any] = {
        "outtmpl": os.path.join(downloads_dir, "%(title)s.%(ext)s"),
        "progress_hooks": [_progress_hook],
        "quiet": True,
        "no_warnings": True,
    }

    if format == "audio":
        ydl_opts["format"] = "bestaudio/best"
        ydl_opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
    else:
        ydl_opts["format"] = "bestvideo+bestaudio/best"
        ydl_opts["merge_output_format"] = "mp4"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        if downloaded_paths:
            return os.path.abspath(downloaded_paths[-1])
        all_files = [
            os.path.join(downloads_dir, f) for f in os.listdir(downloads_dir)
        ]
        if all_files:
            return max(all_files, key=os.path.getmtime)
        return f"Download completed. Files saved to: {downloads_dir}"
    except Exception as exc:
        return f"Error: {exc}"
```

- [ ] **Step 2: Commit**

```bash
git add mcp/public.py
git commit -m "feat: add mcp/public.py — 7 unauthenticated YouTube functions (get_captions bug fixed, channel functions rewritten)"
```

---

## Task 4: Create mcp/auth.py

**Files:**
- Create: `mcp/auth.py`

- [ ] **Step 1: Create mcp/auth.py**

```python
"""Authenticated YouTube tools using the official YouTube Data API v3 (OAuth2).

Requires client_secret.json in the working directory. On first run, a browser
consent screen opens. Credentials are cached to credentials.json.

Required scope: https://www.googleapis.com/auth/youtube.force-ssl

Functions:
    subscribe_to_channel  — subscribe the authenticated user to a channel
    post_comment          — post a top-level comment on a video
"""
from __future__ import annotations

import os
import re
from typing import Any

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from utils import extract_video_id, resolve_channel_url

_SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
_CLIENT_SECRET_FILE = "client_secret.json"
_CREDENTIALS_FILE = "credentials.json"


def _get_authenticated_service() -> Any:
    """Build and return an authenticated YouTube Data API v3 service client.

    1. Loads cached credentials from credentials.json if present.
    2. Refreshes expired credentials using the stored refresh token.
    3. Falls back to a browser-based consent screen on first run.

    Raises:
        FileNotFoundError: If client_secret.json is missing.
    """
    creds: Credentials | None = None
    if os.path.exists(_CREDENTIALS_FILE):
        creds = Credentials.from_authorized_user_file(_CREDENTIALS_FILE, _SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(_CLIENT_SECRET_FILE):
                raise FileNotFoundError(
                    f"OAuth2 client secret file '{_CLIENT_SECRET_FILE}' not found. "
                    "Download it from Google Cloud Console → APIs & Services → "
                    "Credentials → OAuth 2.0 Client IDs → Download JSON, "
                    "then rename it to client_secret.json and place it in the "
                    "working directory."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                _CLIENT_SECRET_FILE, _SCOPES
            )
            creds = flow.run_local_server(port=0)
        with open(_CREDENTIALS_FILE, "w") as fh:
            fh.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def _resolve_channel_id(identifier: str) -> str | None:
    """Extract or resolve a UC* channel ID from any channel identifier.

    Tries in order:
    1. Extract a UC* ID embedded in the string (e.g. from a channel URL).
    2. Use yt-dlp to look up the channel by @handle or name.

    Returns the 24-character UC* channel ID, or None on failure.
    """
    identifier = identifier.strip()
    # Already a bare UC* ID
    if re.match(r'^UC[a-zA-Z0-9_-]{22}$', identifier):
        return identifier
    # UC* ID embedded in a URL (e.g. youtube.com/channel/UCxxx)
    uc_match = re.search(r'UC[a-zA-Z0-9_-]{22}', identifier)
    if uc_match:
        return uc_match.group(0)
    # Resolve handle or name via yt-dlp
    try:
        import yt_dlp
        url = resolve_channel_url(identifier)
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": True,
            "playlistend": 1,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        return info.get("channel_id") or info.get("id")
    except Exception:
        return None


def subscribe_to_channel(channel_identifier: str) -> str:
    """Subscribe the authenticated user to a YouTube channel.

    Accepts UC* channel IDs, @handles, channel URLs, or channel names.

    Args:
        channel_identifier: UC* channel ID, @handle, channel URL, or name.

    Returns:
        Success message with subscription ID, or error string on failure.
        Auth errors are prefixed with "Auth Error:".

    Example:
        >>> subscribe_to_channel("@MrBeast")
        "Successfully subscribed to channel 'UCX6OQ3DkcsbYNE6dos8o2Lg'. Subscription ID: ..."
    """
    channel_id = _resolve_channel_id(channel_identifier)
    if not channel_id:
        return f"Error: Could not resolve a channel ID for '{channel_identifier}'."
    try:
        youtube = _get_authenticated_service()
        payload = {
            "snippet": {
                "resourceId": {
                    "kind": "youtube#channel",
                    "channelId": channel_id,
                }
            }
        }
        response = (
            youtube.subscriptions()
            .insert(part="snippet", body=payload)
            .execute()
        )
        subscription_id = response.get("id", "unknown")
        return (
            f"Successfully subscribed to channel '{channel_id}'. "
            f"Subscription ID: {subscription_id}"
        )
    except FileNotFoundError as exc:
        return f"Auth Error: {exc}"
    except Exception as exc:
        return f"Error: {exc}"


def post_comment(video_id: str, comment_text: str) -> str:
    """Post a top-level comment on a YouTube video as the authenticated user.

    Args:
        video_id: YouTube video URL or 11-character video ID.
        comment_text: Plain-text content of the comment.

    Returns:
        Comment ID and direct URL, or error string on failure.
        Auth errors are prefixed with "Auth Error:".

    Example:
        >>> post_comment("https://youtu.be/dQw4w9WgXcQ", "Great video!")
        "Comment posted. ID: Ugx... URL: https://www.youtube.com/watch?v=dQw4w9WgXcQ&lc=Ugx..."
    """
    vid_id = extract_video_id(video_id)
    if not vid_id:
        return f"Error: '{video_id}' is not a valid YouTube video URL or ID."
    try:
        youtube = _get_authenticated_service()
        payload = {
            "snippet": {
                "videoId": vid_id,
                "topLevelComment": {
                    "snippet": {
                        "textOriginal": comment_text,
                    }
                },
            }
        }
        response = (
            youtube.commentThreads()
            .insert(part="snippet", body=payload)
            .execute()
        )
        comment_id = response.get("id", "unknown")
        comment_url = f"https://www.youtube.com/watch?v={vid_id}&lc={comment_id}"
        return f"Comment posted. ID: {comment_id}. URL: {comment_url}"
    except FileNotFoundError as exc:
        return f"Auth Error: {exc}"
    except Exception as exc:
        return f"Error: {exc}"
```

- [ ] **Step 2: Commit**

```bash
git add mcp/auth.py
git commit -m "feat: add mcp/auth.py — subscribe and post_comment with URL/handle input support"
```

---

## Task 5: Create mcp/server.py

**Files:**
- Create: `mcp/server.py`

- [ ] **Step 1: Create mcp/server.py**

```python
"""YouTube MCP server — exposes all YouTube tools via FastMCP (stdio transport).

Run with:
    uv run mcp/server.py

Registered in .mcp.json for automatic discovery by Claude Code.
"""
from __future__ import annotations

import json
import os
import sys

# Ensure the mcp/ directory is in sys.path so sibling modules are importable.
# When run as `uv run mcp/server.py`, Python sets sys.path[0] to the mcp/
# directory automatically — this insert is a defensive fallback.
_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

# Import our YouTube library modules (resolved from the mcp/ directory above)
from public import (  # noqa: E402
    get_transcript,
    get_captions,
    get_subtitles,
    search_youtube,
    get_channel_info,
    get_channel_videos,
    download_video,
)
from auth import subscribe_to_channel, post_comment  # noqa: E402

# Import FastMCP from the PyPI mcp package (in site-packages).
# This does NOT conflict with our local mcp/ directory because Python looks for
# a 'mcp/' subdirectory inside mcp/ — which doesn't exist — before falling
# through to site-packages where the PyPI mcp package lives.
from mcp.server.fastmcp import FastMCP  # noqa: E402

mcp = FastMCP("youtube")


@mcp.tool()
def youtube_get_transcript(video_id: str) -> str:
    """Get the full text transcript of a YouTube video with timestamps.

    No authentication required.

    Args:
        video_id: YouTube video URL or 11-character video ID.

    Returns:
        JSON array of segments: [{"text": str, "start": float, "duration": float}].
        Returns an error string prefixed with "Error:" on failure.
    """
    result = get_transcript(video_id)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)


@mcp.tool()
def youtube_get_captions(video_id: str) -> str:
    """Get captions including non-speech markers like [Music] and [Applause].

    Prefers auto-generated captions; falls back to manually uploaded English captions.
    No authentication required.

    Args:
        video_id: YouTube video URL or 11-character video ID.

    Returns:
        JSON array of segments: [{"text": str, "start": float, "duration": float}].
        Returns an error string prefixed with "Error:" on failure.
    """
    result = get_captions(video_id)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)


@mcp.tool()
def youtube_get_subtitles(video_id: str, target_language_code: str) -> str:
    """Get machine-translated subtitles for a YouTube video in the target language.

    No authentication required.

    Args:
        video_id: YouTube video URL or 11-character video ID.
        target_language_code: BCP-47 code, e.g. "zh-Hans", "es", "fr", "ja", "de".

    Returns:
        JSON array of translated segments: [{"text": str, "start": float, "duration": float}].
        Returns an error string prefixed with "Error:" on failure.
    """
    result = get_subtitles(video_id, target_language_code)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)


@mcp.tool()
def youtube_search(query: str, limit: int = 5) -> str:
    """Search YouTube by keyword and return structured video results.

    No authentication required.

    Args:
        query: The search query string.
        limit: Maximum number of results to return (default 5).

    Returns:
        JSON array: [{"id": str, "title": str, "link": str,
                      "duration": str, "view_count": int|null}].
        Returns an error string prefixed with "Error:" on failure.
    """
    result = search_youtube(query, limit)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)


@mcp.tool()
def youtube_get_channel_info(identifier: str) -> str:
    """Get metadata for a YouTube channel: name, description, subscriber count.

    No authentication required.

    Args:
        identifier: UC* channel ID, @handle, or bare channel name.

    Returns:
        JSON object: {"channel_id": str, "name": str, "description": str,
                      "subscriber_count": int|null, "url": str}.
        Returns an error string prefixed with "Error:" on failure.
    """
    result = get_channel_info(identifier)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)


@mcp.tool()
def youtube_get_channel_videos(identifier: str, limit: int = 5) -> str:
    """Get the most recent videos uploaded to a YouTube channel.

    No authentication required.

    Args:
        identifier: UC* channel ID, @handle, or bare channel name.
        limit: Maximum number of videos to return (default 5).

    Returns:
        JSON array: [{"video_id": str, "title": str, "duration": str}].
        Returns an error string prefixed with "Error:" on failure.
    """
    result = get_channel_videos(identifier, limit)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)


@mcp.tool()
def youtube_download(url: str, format: str = "video") -> str:
    """Download a YouTube video or extract audio to ./downloads/.

    No authentication required. Audio extraction requires FFmpeg to be installed.

    Args:
        url: Full YouTube video URL.
        format: "video" for best quality MP4 (default), or "audio" for MP3 at 192 kbps.

    Returns:
        Absolute path to the downloaded file.
        Returns an error string prefixed with "Error:" on failure.
    """
    return download_video(url, format)


@mcp.tool()
def youtube_subscribe(channel_identifier: str) -> str:
    """Subscribe the authenticated user to a YouTube channel.

    Requires OAuth2: place client_secret.json in the working directory.
    On first run a browser consent screen opens; credentials are cached to
    credentials.json for subsequent runs.

    Args:
        channel_identifier: UC* channel ID, @handle, channel URL, or channel name.

    Returns:
        Success message with subscription ID.
        Returns "Auth Error:" if client_secret.json is missing.
        Returns "Error:" for other failures (e.g. already subscribed).
    """
    return subscribe_to_channel(channel_identifier)


@mcp.tool()
def youtube_post_comment(video_id: str, comment_text: str) -> str:
    """Post a top-level comment on a YouTube video as the authenticated user.

    Requires OAuth2: place client_secret.json in the working directory.
    On first run a browser consent screen opens; credentials are cached to
    credentials.json for subsequent runs.

    Args:
        video_id: YouTube video URL or 11-character video ID.
        comment_text: Plain-text content of the comment to post.

    Returns:
        Comment ID and direct URL.
        Returns "Auth Error:" if client_secret.json is missing.
        Returns "Error:" for other failures (e.g. comments disabled).
    """
    return post_comment(video_id, comment_text)


if __name__ == "__main__":
    mcp.run()
```

- [ ] **Step 2: Verify server starts without errors (dry run)**

```bash
uv run python -c "
import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'mcp'))
import server
print('Server module loaded OK — tools:', [t for t in dir(server.mcp)])
"
```

Expected: no ImportError, prints tool info.

- [ ] **Step 3: Commit**

```bash
git add mcp/server.py
git commit -m "feat: add mcp/server.py — FastMCP server exposing 9 YouTube tools"
```

---

## Task 6: Create plugin config files

**Files:**
- Create: `.claude-plugin/plugin.json`
- Create: `.mcp.json`

- [ ] **Step 1: Create .claude-plugin/plugin.json**

```json
{
  "name": "youtube-skills",
  "description": "Modular YouTube toolkit for Claude Code: search videos, get transcripts, captions, subtitles, channel info, download media, subscribe, and post comments — backed by an MCP server.",
  "version": "1.0.0",
  "author": {
    "name": "wangzhen5161@gmail.com"
  },
  "license": "MIT",
  "keywords": [
    "youtube",
    "yt-dlp",
    "transcript",
    "captions",
    "subtitles",
    "download",
    "mcp",
    "search",
    "channel"
  ]
}
```

- [ ] **Step 2: Create .mcp.json**

```json
{
  "mcpServers": {
    "youtube": {
      "command": "uv",
      "args": ["run", "--directory", "${CLAUDE_PLUGIN_ROOT}", "mcp/server.py"]
    }
  }
}
```

- [ ] **Step 3: Commit**

```bash
git add .claude-plugin/plugin.json .mcp.json
git commit -m "feat: add plugin manifest and .mcp.json for Claude Code plugin distribution"
```

---

## Task 7: Rewrite transcript, captions, and subtitles skills

**Files:**
- Modify: `skills/youtube-get-transcript/SKILL.md`
- Modify: `skills/youtube-get-captions/SKILL.md`
- Modify: `skills/youtube-get-subtitles/SKILL.md`

- [ ] **Step 1: Rewrite skills/youtube-get-transcript/SKILL.md**

```markdown
---
name: youtube-get-transcript
description: 'Get the full text transcript of a YouTube video with timestamps. Use when asked to summarize, quote, search within, or analyze the spoken content of a YouTube video. Input: a YouTube URL or video ID. No authentication required. Keyword triggers: transcript, video text, what did they say, summarize youtube, extract dialogue, spoken words, youtube text, video content, read the video.'
argument-hint: '<youtube_url_or_video_id>'
---

# YouTube: Get Transcript

Retrieves the default text transcript of a YouTube video via the `youtube_get_transcript` MCP tool. No API key or authentication required.

## When to Use

- Summarize or analyze a YouTube video's spoken content
- Extract text for LLM ingestion or RAG pipelines
- Quote specific moments from a video with timestamps
- Search within a video's dialogue

## How to Use

Call the `youtube_get_transcript` MCP tool:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `video_id` | string | Yes | YouTube video URL or 11-character video ID |

## Output

A JSON array of transcript segments:

```json
[
  {"text": "Never gonna give you up", "start": 0.0, "duration": 4.5},
  {"text": "Never gonna let you down", "start": 4.5, "duration": 3.2}
]
```

- `text` — the spoken text
- `start` — segment start time in seconds from the beginning
- `duration` — segment length in seconds

## Error Handling

| Error string | Cause |
|---|---|
| `Error: '...' is not a valid YouTube video URL or ID` | Bad URL or ID format — check input |
| `Error: Transcripts are disabled for video '...'` | Owner disabled transcripts — no fix |
| `Error: No transcript found for video '...'` | No transcript available for this video |
```

- [ ] **Step 2: Rewrite skills/youtube-get-captions/SKILL.md**

```markdown
---
name: youtube-get-captions
description: 'Get captions for a YouTube video including non-speech sound markers like [Music], [Applause], and [Laughter]. Use for accessibility analysis, sound event detection, or when you need richer caption context beyond plain speech. Prefers auto-generated captions over manually uploaded ones. Input: YouTube URL or video ID. No authentication required. Keyword triggers: captions, CC, closed captions, auto-generated captions, music markers, sound indicators, accessibility, non-speech.'
argument-hint: '<youtube_url_or_video_id>'
---

# YouTube: Get Captions

Retrieves captions for a YouTube video via the `youtube_get_captions` MCP tool. Prioritises auto-generated captions (which include non-speech markers such as `[Music]`, `[Applause]`, `[Laughter]`). Falls back to manually uploaded English captions. No authentication required.

## When to Use

- Analyse audio events alongside speech (sound design, music placement)
- Accessibility review — check what hearing-impaired viewers see
- When `[Music]` or `[Applause]` markers are needed
- Distinguish auto-generated from human-curated captions

## How to Use

Call the `youtube_get_captions` MCP tool:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `video_id` | string | Yes | YouTube video URL or 11-character video ID |

## Output

A JSON array of caption segments:

```json
[
  {"text": "[Music]", "start": 0.0, "duration": 3.0},
  {"text": "We're no strangers to love", "start": 3.0, "duration": 2.5}
]
```

## Fallback Priority

1. Auto-generated captions (`is_generated = true`) — preferred, contains `[Music]` etc.
2. Manually uploaded English captions — fallback

## Error Handling

| Error string | Cause |
|---|---|
| `Error: Transcripts are disabled for video '...'` | Owner disabled captions |
| `Error: No captions found for video '...'` | No caption track exists for this video |
```

- [ ] **Step 3: Rewrite skills/youtube-get-subtitles/SKILL.md**

```markdown
---
name: youtube-get-subtitles
description: 'Get machine-translated subtitles for a YouTube video in any supported language. Use when you need video content in a language other than the original — for multilingual pipelines, localisation checks, or cross-language research. Input: YouTube URL or video ID plus a BCP-47 language code. No authentication required. Keyword triggers: translate video, subtitles, multilingual, localization, foreign language, Chinese subtitles, Spanish subtitles, zh-Hans, Japanese subtitles.'
argument-hint: '<youtube_url_or_video_id> <language_code>'
---

# YouTube: Get Subtitles

Retrieves machine-translated subtitles for a YouTube video in the specified language via the `youtube_get_subtitles` MCP tool. Uses YouTube's own translation service — no external LLM or quota consumed.

## When to Use

- Get video content in a non-English language
- Multilingual content pipelines or localisation reviews
- Cross-language research over video corpora

## How to Use

Call the `youtube_get_subtitles` MCP tool:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `video_id` | string | Yes | YouTube video URL or 11-character video ID |
| `target_language_code` | string | Yes | BCP-47 language code (see table below) |

### Common Language Codes

| Code | Language |
|------|----------|
| `zh-Hans` | Simplified Chinese |
| `zh-Hant` | Traditional Chinese |
| `es` | Spanish |
| `fr` | French |
| `de` | German |
| `ja` | Japanese |
| `ko` | Korean |
| `pt` | Portuguese |
| `ar` | Arabic |
| `hi` | Hindi |

## Output

A JSON array of translated subtitle segments:

```json
[
  {"text": "永远不会放弃你", "start": 0.0, "duration": 4.5},
  {"text": "永远不会让你失望", "start": 4.5, "duration": 3.2}
]
```

## Notes

- Translation is YouTube's own machine translation — quality varies by language pair.
- If no English transcript exists, the first available transcript is used as source.

## Error Handling

| Error string | Cause |
|---|---|
| `Error: Transcripts are disabled for video '...'` | Owner disabled captions |
| `Error: No transcript found for video '...'` | No source transcript available |
```

- [ ] **Step 4: Commit**

```bash
git add skills/youtube-get-transcript/SKILL.md skills/youtube-get-captions/SKILL.md skills/youtube-get-subtitles/SKILL.md
git commit -m "feat: rewrite transcript/captions/subtitles skills as self-contained MCP-backed skills"
```

---

## Task 8: Rewrite search and channel skills; create youtube-channel-videos

**Files:**
- Modify: `skills/youtube-search/SKILL.md`
- Modify: `skills/youtube-channel-info/SKILL.md`
- Create: `skills/youtube-channel-videos/SKILL.md`

- [ ] **Step 1: Rewrite skills/youtube-search/SKILL.md**

```markdown
---
name: youtube-search
description: 'Search YouTube for videos by keyword and return structured results with titles, links, durations, and view counts. Use when discovering content on a topic, building a list of video IDs for further processing, or researching what videos exist on a subject. No authentication required. Keyword triggers: search youtube, find videos, youtube query, video discovery, look up youtube, find videos about, what videos exist on.'
argument-hint: '<query> [limit]'
---

# YouTube: Search

Searches YouTube by keyword and returns structured video metadata via the `youtube_search` MCP tool. No API quota consumed.

## When to Use

- Discover YouTube videos on a topic
- Build a list of video IDs for batch transcript extraction
- Research what content exists on a subject
- Feed search results to an LLM for selection or ranking

## How to Use

Call the `youtube_search` MCP tool:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `query` | string | Yes | — | YouTube search query string |
| `limit` | integer | No | `5` | Maximum number of results to return |

## Output

A JSON array of video result objects:

```json
[
  {
    "id": "rfscVS0vtbw",
    "title": "Learn Python - Full Course for Beginners",
    "link": "https://www.youtube.com/watch?v=rfscVS0vtbw",
    "duration": "4:26:52",
    "view_count": 35000000
  }
]
```

- `id` — 11-character video ID (pass directly to `youtube_get_transcript`, `youtube_download`, etc.)
- `title` — video title
- `link` — full watch URL
- `duration` — formatted duration string
- `view_count` — raw integer view count (may be `null` for some results)

## Error Handling

| Error string | Cause |
|---|---|
| `Error: No results found.` | Query returned no results |
| `Error: ...` | yt-dlp network or parsing failure |
```

- [ ] **Step 2: Rewrite skills/youtube-channel-info/SKILL.md**

```markdown
---
name: youtube-channel-info
description: 'Get metadata about a YouTube channel: name, description, subscriber count, and channel URL. Use when you need to know about a channel itself rather than its videos. Accepts UC* channel IDs, @handles, or channel names. No authentication required. Keyword triggers: channel info, channel details, youtube channel, subscriber count, channel description, about this channel, channel metadata, who is this channel.'
argument-hint: '<channel_id_or_handle_or_name>'
---

# YouTube: Get Channel Info

Retrieves metadata for a YouTube channel via the `youtube_get_channel_info` MCP tool. Accepts UC* IDs, @handles, or bare channel names. No authentication required.

## When to Use

- Look up a channel's name, description, or subscriber count
- Resolve a channel handle to its UC* ID
- Verify a channel exists before fetching its videos

## How to Use

Call the `youtube_get_channel_info` MCP tool:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `identifier` | string | Yes | UC* channel ID, @handle, or channel name |

### Identifier Formats

| Input | Example |
|-------|---------|
| UC* channel ID | `UCuAXFkgsw1L7xaCfnd5JJOw` |
| @handle | `@MrBeast` |
| Bare name | `MrBeast` |

## Output

A JSON object with channel metadata:

```json
{
  "channel_id": "UCuAXFkgsw1L7xaCfnd5JJOw",
  "name": "MrBeast",
  "description": "SUBSCRIBE OR I TAKE YOUR DOG",
  "subscriber_count": 350000000,
  "url": "https://www.youtube.com/@MrBeast"
}
```

- `subscriber_count` is an integer or `null` if not publicly available.
- `description` is truncated to 500 characters.

## Error Handling

| Error string | Cause |
|---|---|
| `Error: No channel found for '...'` | Channel does not exist or is private |
| `Error: ...` | yt-dlp network or parsing failure |
```

- [ ] **Step 3: Create skills/youtube-channel-videos/ directory and SKILL.md**

Create `skills/youtube-channel-videos/SKILL.md`:

```markdown
---
name: youtube-channel-videos
description: 'Get the most recent videos uploaded to a YouTube channel. Returns a list of video IDs, titles, and durations. Use when you need to browse or process the latest content from a channel. Accepts UC* channel IDs, @handles, or channel names. No authentication required. Keyword triggers: latest videos, recent uploads, channel videos, what did they post, new videos from channel, channel uploads, video list.'
argument-hint: '<channel_id_or_handle_or_name> [limit]'
---

# YouTube: Get Channel Videos

Retrieves the most recent public videos from a YouTube channel via the `youtube_get_channel_videos` MCP tool. No authentication required.

## When to Use

- Browse the latest uploads from a channel
- Build a list of video IDs for batch transcript or download processing
- Monitor what a channel has published recently

## How to Use

Call the `youtube_get_channel_videos` MCP tool:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `identifier` | string | Yes | — | UC* channel ID, @handle, or channel name |
| `limit` | integer | No | `5` | Maximum number of videos to return |

### Identifier Formats

| Input | Example |
|-------|---------|
| UC* channel ID | `UCuAXFkgsw1L7xaCfnd5JJOw` |
| @handle | `@MrBeast` |
| Bare name | `MrBeast` |

## Output

A JSON array of the most recent videos:

```json
[
  {
    "video_id": "dQw4w9WgXcQ",
    "title": "Rick Astley - Never Gonna Give You Up",
    "duration": "3:33"
  }
]
```

- `video_id` — pass directly to `youtube_get_transcript`, `youtube_download`, etc.
- `duration` — formatted duration string (e.g. `"10:23"`, `"1:04:52"`)

## Error Handling

| Error string | Cause |
|---|---|
| `Error: No videos found for '...'` | Channel has no public videos or does not exist |
| `Error: ...` | yt-dlp network or parsing failure |
```

- [ ] **Step 4: Commit**

```bash
git add skills/youtube-search/SKILL.md skills/youtube-channel-info/SKILL.md skills/youtube-channel-videos/SKILL.md
git commit -m "feat: rewrite search/channel-info skills, add new youtube-channel-videos skill"
```

---

## Task 9: Rewrite download, subscribe, and post-comment skills

**Files:**
- Modify: `skills/youtube-download/SKILL.md`
- Modify: `skills/youtube-subscribe/SKILL.md`
- Modify: `skills/youtube-post-comment/SKILL.md`

- [ ] **Step 1: Rewrite skills/youtube-download/SKILL.md**

```markdown
---
name: youtube-download
description: 'Download a YouTube video as an MP4 file or extract its audio as an MP3 file to ./downloads/. Use when the media file itself is needed — for offline processing, audio transcription with Whisper, video analysis, or archiving. No authentication required. Audio extraction requires FFmpeg. Keyword triggers: download youtube, save video, extract audio, yt-dlp, mp4, mp3, offline video, whisper transcribe, save mp3, download audio.'
argument-hint: '<youtube_url> [video|audio]'
---

# YouTube: Download Video / Audio

Downloads a YouTube video or extracts its audio to `./downloads/` via the `youtube_download` MCP tool. No API key required.

## When to Use

- Download a video for offline processing or archiving
- Extract audio for transcription with Whisper or similar tools
- Obtain the highest-quality video+audio combined stream
- Build local media datasets from YouTube content

## Prerequisites

Audio downloads (`format: "audio"`) require **FFmpeg** installed on the system:
- Windows: `winget install ffmpeg`
- macOS: `brew install ffmpeg`
- Linux: `sudo apt install ffmpeg`

Video downloads do not require FFmpeg.

## How to Use

Call the `youtube_download` MCP tool:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `url` | string | Yes | — | Full YouTube video URL |
| `format` | string | No | `"video"` | `"video"` for MP4, or `"audio"` for MP3 |

## Output

The absolute path to the downloaded file:

```
C:\Users\user\project\downloads\Rick Astley - Never Gonna Give You Up.mp4
```

Files are saved to `./downloads/` relative to the working directory. The directory is created automatically if it does not exist.

## Notes

- Video: `bestvideo+bestaudio` merged into MP4.
- Audio: `bestaudio` extracted to MP3 at 192 kbps (requires FFmpeg).

## Error Handling

| Error string | Cause |
|---|---|
| `Error: ...FFmpeg...` | FFmpeg not installed (audio format only) |
| `Error: ...` | Network failure or invalid URL |
```

- [ ] **Step 2: Rewrite skills/youtube-subscribe/SKILL.md**

```markdown
---
name: youtube-subscribe
description: 'Subscribe the authenticated Google account to a YouTube channel programmatically. Use when an agent needs to follow a channel on behalf of a user, automate channel following, or manage subscriptions. Requires OAuth2 authentication via client_secret.json. Accepts UC* channel IDs, @handles, channel URLs, or channel names. Keyword triggers: subscribe channel, follow youtube, youtube subscription, add subscription, follow channel, subscribe to.'
argument-hint: '<channel_id_or_handle_or_url>'
---

# YouTube: Subscribe to Channel

Subscribes the authenticated YouTube account to a channel via the `youtube_subscribe` MCP tool. Uses the official YouTube Data API v3. Requires OAuth2 authentication.

## When to Use

- Subscribe a user's account to a channel programmatically
- Automate channel following as part of an onboarding workflow
- An agent needs to follow a creator on the user's behalf

## Prerequisites

OAuth2 authentication is required. Complete this setup once:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create or select a project → Enable **YouTube Data API v3**
3. APIs & Services → Credentials → **Create OAuth 2.0 Client ID** → Desktop app
4. Download the JSON → rename it to `client_secret.json`
5. Place `client_secret.json` in the **working directory**

On first run, a browser consent screen opens. Credentials are cached to `credentials.json` for all subsequent runs.

**Required scope:** `https://www.googleapis.com/auth/youtube.force-ssl`

## How to Use

Call the `youtube_subscribe` MCP tool:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `channel_identifier` | string | Yes | UC* channel ID, @handle, channel URL, or channel name |

### Accepted Input Formats

| Input | Example |
|-------|---------|
| UC* channel ID | `UCuAXFkgsw1L7xaCfnd5JJOw` |
| @handle | `@MrBeast` |
| Channel URL | `https://www.youtube.com/@MrBeast` |
| Bare name | `MrBeast` |

## Output

```
Successfully subscribed to channel 'UCuAXFkgsw1L7xaCfnd5JJOw'. Subscription ID: ABc123...
```

## Error Handling

| Error string | Cause |
|---|---|
| `Auth Error: OAuth2 client secret file '...' not found` | Missing `client_secret.json` |
| `Error: subscriptionDuplicate` | Already subscribed to this channel |
| `Error: Could not resolve a channel ID for '...'` | Handle or name could not be resolved |
| `Error: forbidden` | Insufficient OAuth scope or API disabled |
```

- [ ] **Step 3: Rewrite skills/youtube-post-comment/SKILL.md**

```markdown
---
name: youtube-post-comment
description: 'Post a top-level public comment on a YouTube video as the authenticated user. Use when an agent needs to leave feedback on a video, test comment moderation pipelines, or automate community engagement. Requires OAuth2 authentication via client_secret.json. Accepts video URLs or IDs. Keyword triggers: post comment, leave comment, youtube comment, add comment, write comment, comment on video, comment thread.'
argument-hint: '<video_id_or_url> "<comment_text>"'
---

# YouTube: Post Comment

Posts a top-level public comment on a YouTube video as the authenticated user via the `youtube_post_comment` MCP tool. Uses the official YouTube Data API v3. Requires OAuth2 authentication.

## When to Use

- Post agent-generated or automated comments on videos
- Test comment moderation or community management pipelines
- Provide feedback on a video as part of an agent workflow

## Prerequisites

OAuth2 authentication is required. Complete this setup once:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create or select a project → Enable **YouTube Data API v3**
3. APIs & Services → Credentials → **Create OAuth 2.0 Client ID** → Desktop app
4. Download the JSON → rename it to `client_secret.json`
5. Place `client_secret.json` in the **working directory**

On first run, a browser consent screen opens. Credentials are cached to `credentials.json` for all subsequent runs.

**Required scope:** `https://www.googleapis.com/auth/youtube.force-ssl`

## How to Use

Call the `youtube_post_comment` MCP tool:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `video_id` | string | Yes | YouTube video URL or 11-character video ID |
| `comment_text` | string | Yes | Plain-text content of the comment |

## Output

```
Comment posted. ID: UgxABC123.... URL: https://www.youtube.com/watch?v=dQw4w9WgXcQ&lc=UgxABC123...
```

## Notes

- Comments are posted as top-level threads, not as replies.
- Markdown and HTML in `comment_text` are not rendered — plain text only.
- The comment appears immediately if the channel has no moderation queue.

## Error Handling

| Error string | Cause |
|---|---|
| `Auth Error: OAuth2 client secret file '...' not found` | Missing `client_secret.json` |
| `Error: commentsDisabled` | Video owner disabled comments |
| `Error: processingFailure` | Invalid video ID or transient API issue |
```

- [ ] **Step 4: Commit**

```bash
git add skills/youtube-download/SKILL.md skills/youtube-subscribe/SKILL.md skills/youtube-post-comment/SKILL.md
git commit -m "feat: rewrite download/subscribe/post-comment skills as self-contained MCP-backed skills"
```

---

## Task 10: Remove old files

**Files:**
- Delete: `youtube_skills/` (entire directory)
- Delete: `skills/youtube-download/scripts/`
- Delete: `skills/youtube-get-transcript/scripts/`
- Delete: `skills/youtube-get-captions/scripts/`
- Delete: `skills/youtube-get-subtitles/scripts/`
- Delete: `skills/youtube-subscribe/scripts/`
- Delete: `skills/youtube-post-comment/scripts/`
- Delete: `skills/youtube-search/scripts/`

- [ ] **Step 1: Remove old youtube_skills package and all scripts directories**

```bash
git rm -r youtube_skills/
git rm -r skills/youtube-download/scripts/
git rm -r skills/youtube-get-transcript/scripts/
git rm -r skills/youtube-get-captions/scripts/
git rm -r skills/youtube-get-subtitles/scripts/
git rm -r skills/youtube-subscribe/scripts/
git rm -r skills/youtube-post-comment/scripts/
git rm -r skills/youtube-search/scripts/
```

- [ ] **Step 2: Commit removal**

```bash
git commit -m "chore: remove youtube_skills/ package and all skills/*/scripts/ — replaced by mcp/ and MCP tools"
```

---

## Task 11: Update CLAUDE.md

**Files:**
- Modify: `CLAUDE.md`

- [ ] **Step 1: Rewrite CLAUDE.md**

Replace the entire file with:

```markdown
# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

## Project Overview

This is a YouTube agentic skills toolkit packaged as a Claude Code plugin. It exposes 9 YouTube tools via a FastMCP server and provides matching Claude Code skills for each tool.

**Plugin install (once pushed to GitHub):**
```
/plugin marketplace add <your-github-org>/youtube-skills
```

## Architecture

```
mcp/
├── server.py     ← FastMCP server entry point (run via .mcp.json)
├── public.py     ← Unauthenticated tools (yt-dlp + youtube-transcript-api)
├── auth.py       ← Authenticated tools (YouTube Data API v3 via OAuth2)
└── utils.py      ← Shared helpers: extract_video_id, resolve_channel_url

skills/           ← Claude Code skill files (self-contained MCP-backed instructions)
.mcp.json         ← Registers the MCP server (auto-discovered by Claude Code)
.claude-plugin/
└── plugin.json   ← Plugin manifest
```

## Running the MCP Server

```bash
uv sync           # install dependencies (one-time)
uv run mcp/server.py
```

The server is registered automatically via `.mcp.json`.

## MCP Tools (9 total)

### Unauthenticated (mcp/public.py)

| Tool | Function | Description |
|------|----------|-------------|
| `youtube_get_transcript` | `get_transcript(video_id)` | Raw transcript with timestamps |
| `youtube_get_captions` | `get_captions(video_id)` | Captions incl. [Music], [Applause] |
| `youtube_get_subtitles` | `get_subtitles(video_id, lang)` | Translated subtitles |
| `youtube_search` | `search_youtube(query, limit)` | Keyword search |
| `youtube_get_channel_info` | `get_channel_info(identifier)` | Channel metadata |
| `youtube_get_channel_videos` | `get_channel_videos(identifier, limit)` | Latest videos |
| `youtube_download` | `download_video(url, format)` | Download MP4 or MP3 |

### Authenticated — requires client_secret.json (mcp/auth.py)

| Tool | Function | Description |
|------|----------|-------------|
| `youtube_subscribe` | `subscribe_to_channel(identifier)` | Subscribe to a channel |
| `youtube_post_comment` | `post_comment(video_id, text)` | Post a comment |

## Authentication Setup (Authenticated Tools Only)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create/select a project → Enable **YouTube Data API v3**
3. APIs & Services → Credentials → **Create OAuth 2.0 Client ID** → Desktop app
4. Download JSON → rename to `client_secret.json` → place in working directory

On first run, a browser consent screen opens. Credentials are cached to `credentials.json`.

**Required scope:** `https://www.googleapis.com/auth/youtube.force-ssl`

## FFmpeg (audio downloads only)

Required for `youtube_download` with `format="audio"`:
- Windows: `winget install ffmpeg`
- macOS: `brew install ffmpeg`
- Linux: `sudo apt install ffmpeg`

## Error Handling Convention

All functions return error strings prefixed with `"Error:"` or `"Auth Error:"` on failure. MCP tools pass these through as-is so skills can detect and relay them to the user.

## Running Tests

```bash
uv run pytest tests/ -v
```
```

- [ ] **Step 2: Commit**

```bash
git add CLAUDE.md
git commit -m "docs: update CLAUDE.md to reflect mcp/ architecture and plugin structure"
```

---

## Done

At this point the repository contains:
- `mcp/` with all Python logic and the FastMCP server
- 9 skills in `skills/` — self-contained, MCP-backed, properly structured
- Plugin manifest + `.mcp.json` for distribution
- No old `youtube_skills/` package, no `scripts/` folders
- All bugs fixed, two new channel functions, URL input support throughout

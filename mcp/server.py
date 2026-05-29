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

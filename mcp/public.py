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


def download_video(url: str, media_format: str = "video") -> str:
    """Download a YouTube video or extract audio to ./downloads/.

    Args:
        url: Full YouTube video URL.
        media_format: "video" for MP4 best quality (default), or "audio" for
                      MP3 at 192 kbps (requires FFmpeg).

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

    if media_format == "audio":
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

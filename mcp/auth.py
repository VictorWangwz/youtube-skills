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
        raw_id = info.get("channel_id") or info.get("id") or ""
        # Validate the resolved ID looks like a real UC* channel ID
        if re.match(r'^UC[a-zA-Z0-9_-]{22}$', raw_id):
            return raw_id
        return None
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

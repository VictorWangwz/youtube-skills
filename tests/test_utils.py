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

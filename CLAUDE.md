# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a YouTube agentic skills toolkit with 9 skills backed by a FastMCP server. All YouTube
functionality is exposed as MCP tools via `mcp/server.py` — skills invoke these tools directly
rather than running Python scripts.

**Two capability groups:**
- **Unauthenticated** (`mcp/public.py`): `yt-dlp` + `youtube-transcript-api` — no API key required
- **Authenticated** (`mcp/auth.py`): YouTube Data API v3 via OAuth2 — requires `client_secret.json`

## MCP Server

The FastMCP server is registered in `.mcp.json` and starts automatically when Claude Code opens
this project. Tools are prefixed with `youtube_`:

| MCP Tool | Description |
|----------|-------------|
| `youtube_get_transcript` | Full text transcript with timestamps |
| `youtube_get_captions` | Captions including `[Music]`, `[Applause]` markers |
| `youtube_get_subtitles` | Machine-translated subtitles in a target language |
| `youtube_search` | Keyword video search |
| `youtube_get_channel_info` | Channel metadata (name, description, subscriber count) |
| `youtube_get_channel_videos` | Recent uploads from a channel |
| `youtube_download` | Download video (MP4) or audio (MP3) |
| `youtube_subscribe` | Subscribe authenticated user to a channel (OAuth2) |
| `youtube_post_comment` | Post a top-level comment on a video (OAuth2) |

All tools accept YouTube URLs wherever a video ID or channel ID is expected.

## Common Commands

```bash
# Install dependencies (one-time setup)
uv sync

# Run the MCP server manually (Claude Code starts it automatically via .mcp.json)
uv run mcp/server.py

# Run tests
uv run pytest tests/
```

## Code Organization

```
mcp/
├── server.py      # FastMCP server — 9 @mcp.tool() decorated functions
├── public.py      # 7 unauthenticated functions (yt-dlp, youtube-transcript-api)
├── auth.py        # 2 OAuth2 functions (YouTube Data API v3)
└── utils.py       # Shared helpers: extract_video_id(), resolve_channel_url()

.claude/skills/
└── <skill-name>/
    └── SKILL.md   # Skill frontmatter + MCP tool invocation instructions

tests/
└── test_utils.py  # Unit tests for mcp/utils.py (no network required)
```

## Adding a New Tool

1. Add the core function to `mcp/public.py` or `mcp/auth.py`
2. Add a `@mcp.tool()` wrapper in `mcp/server.py`
3. Create `.claude/skills/<skill-name>/SKILL.md` with the frontmatter and MCP tool procedure
4. Add unit tests in `tests/`

## Authentication Setup (Authenticated Tools Only)

`youtube_subscribe` and `youtube_post_comment` require OAuth2:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create/select a project → Enable **YouTube Data API v3**
3. APIs & Services → Credentials → **Create OAuth 2.0 Client ID** → Desktop app
4. Download JSON → rename to `client_secret.json`
5. Place `client_secret.json` in the project root (working directory)

On first run, a browser consent screen opens. Credentials cache to `credentials.json`.

Required scope: `https://www.googleapis.com/auth/youtube.force-ssl`

## External Dependencies

- **FFmpeg** (optional): Required for `youtube_download` with `format="audio"` (MP3 extraction)
  - Windows: `winget install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`

## File Output Locations

- Video/audio downloads: `./downloads/` (created automatically by the download tool)
- OAuth credentials: `credentials.json` (cached after first OAuth consent)

## Error Handling Convention

All `mcp/public.py` and `mcp/auth.py` functions return error strings prefixed with `"Error:"` or
`"Auth Error:"` on failure. MCP tool wrappers in `server.py` propagate these strings as-is.

## Import Path Note

`mcp/server.py` inserts the `mcp/` directory into `sys.path[0]` so that sibling modules
(`public`, `auth`, `utils`) are importable with bare names. The PyPI `mcp` package (FastMCP) is
resolved from site-packages, not the local `mcp/` directory, because Python looks for a
`mcp/mcp/` subdirectory (which doesn't exist) before falling through to site-packages.

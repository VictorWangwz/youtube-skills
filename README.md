# youtube-skills

A YouTube toolkit for [Claude Code](https://claude.ai/code) — 9 skills backed by a FastMCP server. Search videos, fetch transcripts and captions, translate subtitles, look up channels, download media, subscribe, and post comments — all from Claude Code with no manual scripting.

## Skills

| Skill | Description | Auth |
|---|---|---|
| `/youtube-search` | Search YouTube by keyword | None |
| `/youtube-get-transcript` | Full text transcript with timestamps | None |
| `/youtube-get-captions` | Captions including `[Music]` / `[Applause]` markers | None |
| `/youtube-get-subtitles` | Machine-translated subtitles in any language | None |
| `/youtube-channel-info` | Channel name, description, subscriber count | None |
| `/youtube-channel-videos` | Latest uploads from a channel | None |
| `/youtube-download` | Download video (MP4) or extract audio (MP3) | None |
| `/youtube-subscribe` | Subscribe authenticated user to a channel | OAuth2 |
| `/youtube-post-comment` | Post a top-level comment on a video | OAuth2 |

All tools accept full YouTube URLs wherever a video ID or channel identifier is expected.

---

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/VictorWangwz/youtube-skills.git
cd youtube-skills
uv sync
```

> Requires [uv](https://docs.astral.sh/uv/). Install with `pip install uv` or `curl -LsSf https://astral.sh/uv/install.sh | sh`.

### 2. Open in Claude Code

```bash
claude .
```

The MCP server starts automatically (registered in `.mcp.json`). All 9 skills are immediately available via `/`.

### 3. Use a skill

Type `/` in Claude Code and select any `youtube-*` skill, or just describe what you want:

```
/youtube-search python tutorials 10
/youtube-get-transcript https://www.youtube.com/watch?v=dQw4w9WgXcQ
/youtube-channel-videos @MrBeast 5
/youtube-download https://youtu.be/dQw4w9WgXcQ audio
```

---

## Skills in Detail

### `/youtube-search` — Search YouTube
Search by keyword. Returns video IDs, titles, durations, and view counts.
```
/youtube-search <query> [limit]

/youtube-search "machine learning tutorial" 5
```

### `/youtube-get-transcript` — Get Transcript
Retrieves the default text transcript with timestamps.
```
/youtube-get-transcript <url_or_video_id>

/youtube-get-transcript https://www.youtube.com/watch?v=dQw4w9WgXcQ
/youtube-get-transcript dQw4w9WgXcQ
```

### `/youtube-get-captions` — Get Captions
Like transcript but includes non-speech markers (`[Music]`, `[Applause]`). Prefers auto-generated tracks.
```
/youtube-get-captions <url_or_video_id>
```

### `/youtube-get-subtitles` — Translated Subtitles
Machine-translated subtitles in any language using YouTube's translation service.
```
/youtube-get-subtitles <url_or_video_id> <language_code>

/youtube-get-subtitles dQw4w9WgXcQ zh-Hans
/youtube-get-subtitles dQw4w9WgXcQ es
```

Common language codes: `zh-Hans` (Simplified Chinese), `zh-Hant` (Traditional Chinese), `es` (Spanish), `fr` (French), `de` (German), `ja` (Japanese), `ko` (Korean), `ar` (Arabic), `hi` (Hindi).

### `/youtube-channel-info` — Channel Metadata
Returns name, description, subscriber count, and canonical URL for any channel.
```
/youtube-channel-info <channel_id_or_handle_or_name>

/youtube-channel-info @MrBeast
/youtube-channel-info UCX6OQ3DkcsbYNE6dos8o2Lg
```

### `/youtube-channel-videos` — Latest Channel Uploads
Lists the most recent public videos from a channel.
```
/youtube-channel-videos <channel_id_or_handle_or_name> [limit]

/youtube-channel-videos @mkbhd 10
```

### `/youtube-download` — Download Video or Audio
Downloads to `./downloads/`. Audio extraction requires [FFmpeg](#ffmpeg).
```
/youtube-download <url> [video|audio]

/youtube-download https://www.youtube.com/watch?v=dQw4w9WgXcQ video
/youtube-download https://www.youtube.com/watch?v=dQw4w9WgXcQ audio
```

### `/youtube-subscribe` — Subscribe to a Channel *(OAuth2)*
Subscribes the authenticated Google account to a channel.
```
/youtube-subscribe <channel_id_or_handle_or_url>

/youtube-subscribe @MrBeast
```

### `/youtube-post-comment` — Post a Comment *(OAuth2)*
Posts a top-level comment on a video as the authenticated user.
```
/youtube-post-comment <url_or_video_id> "<comment>"

/youtube-post-comment dQw4w9WgXcQ "Great video!"
```

---

## OAuth2 Setup (Subscribe & Post Comment only)

The `/youtube-subscribe` and `/youtube-post-comment` skills require a one-time OAuth2 setup:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create or select a project → Enable **YouTube Data API v3**
3. **APIs & Services → Credentials → Create OAuth 2.0 Client ID → Desktop app**
4. Download the JSON file → rename it to `client_secret.json`
5. Place `client_secret.json` in the project root directory

On first use, a browser consent screen opens. Credentials are cached to `credentials.json` for all subsequent runs.

> **Security:** `client_secret.json` and `credentials.json` are in `.gitignore` and will never be committed.

---

## FFmpeg

Required only for audio extraction (`/youtube-download ... audio`):

| OS | Command |
|---|---|
| Windows | `winget install ffmpeg` |
| macOS | `brew install ffmpeg` |
| Linux | `sudo apt install ffmpeg` |

---

## Project Structure

```
youtube-skills/
├── .mcp.json                        # MCP server registration (auto-starts in Claude Code)
├── .claude-plugin/plugin.json       # Claude Code plugin manifest
├── .claude/skills/                  # Skills auto-discovered by Claude Code
│   ├── youtube-get-transcript/SKILL.md
│   ├── youtube-get-captions/SKILL.md
│   ├── youtube-get-subtitles/SKILL.md
│   ├── youtube-search/SKILL.md
│   ├── youtube-channel-info/SKILL.md
│   ├── youtube-channel-videos/SKILL.md
│   ├── youtube-download/SKILL.md
│   ├── youtube-subscribe/SKILL.md
│   └── youtube-post-comment/SKILL.md
├── mcp/
│   ├── server.py                    # FastMCP server — 9 @mcp.tool() functions
│   ├── public.py                    # 7 unauthenticated functions (yt-dlp, transcript-api)
│   ├── auth.py                      # 2 OAuth2 functions (YouTube Data API v3)
│   └── utils.py                     # Shared helpers
├── tests/
│   └── test_utils.py                # Unit tests (no network required)
└── pyproject.toml
```

## Adding a New Tool

1. Add the core function to `mcp/public.py` or `mcp/auth.py`
2. Add a `@mcp.tool()` wrapper in `mcp/server.py`
3. Create `.claude/skills/<skill-name>/SKILL.md` with the frontmatter and MCP tool procedure
4. Add unit tests in `tests/`

---

## Running Tests

```bash
uv run pytest tests/ -v
```

13 unit tests, no network required.

---

## Dependencies

| Package | Purpose |
|---|---|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Video search, channel info, download |
| [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) | Transcripts, captions, subtitles |
| [google-api-python-client](https://github.com/googleapis/google-api-python-client) | YouTube Data API v3 (OAuth2 tools) |
| [mcp](https://github.com/modelcontextprotocol/python-sdk) | FastMCP server framework |

---

## License

MIT

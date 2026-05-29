# YouTube Skills MCP Redesign

**Date:** 2026-05-26
**Status:** Approved

## Overview

Redesign the YouTube skills toolkit from a script-based architecture to an
MCP-backed, Claude Code plugin architecture. Skills become self-contained agent
instructions that call named MCP tools. The shared Python library is
consolidated into a `mcp/` package. All existing bugs are fixed, two new
functions are introduced, every skill is rewritten to the correct Claude Code
skill format, and the project is structured as a distributable plugin.

---

## 1. Directory Structure

```
youtube-skills/
├── .claude-plugin/
│   └── plugin.json      ← plugin manifest (name, version, author, keywords)
├── mcp/
│   ├── __init__.py
│   ├── server.py        ← FastMCP entry point (stdio MCP server)
│   ├── public.py        ← Unauthenticated tools (was youtube_skills/module_a.py)
│   ├── auth.py          ← Authenticated tools (was youtube_skills/module_b.py)
│   └── utils.py         ← Shared helpers
├── skills/
│   ├── youtube-get-transcript/SKILL.md
│   ├── youtube-get-captions/SKILL.md
│   ├── youtube-get-subtitles/SKILL.md
│   ├── youtube-search/SKILL.md
│   ├── youtube-channel-info/SKILL.md      ← channel metadata only (was incomplete)
│   ├── youtube-channel-videos/SKILL.md    ← NEW: latest videos from a channel
│   ├── youtube-download/SKILL.md
│   ├── youtube-subscribe/SKILL.md
│   └── youtube-post-comment/SKILL.md
├── .mcp.json            ← MCP server registration (plugin-native, auto-discovered)
├── pyproject.toml       ← adds mcp[cli] dependency
└── CLAUDE.md

Removed:
- youtube_skills/          (replaced by mcp/)
- skills/*/scripts/        (skills use MCP tools, not scripts)
- .claude/settings.json    (replaced by .mcp.json for plugin compatibility)
```

---

## 2. MCP Server (`mcp/server.py`)

Uses `mcp.server.fastmcp.FastMCP` — decorator-based, tool docstrings and type
hints become tool descriptions automatically.

### Tools exposed (9 total)

| Tool | Module | Notes |
|---|---|---|
| `youtube_get_transcript` | public.py | |
| `youtube_get_captions` | public.py | |
| `youtube_get_subtitles` | public.py | |
| `youtube_search` | public.py | |
| `youtube_get_channel_info` | public.py | NEW — channel metadata |
| `youtube_get_channel_videos` | public.py | NEW — latest video list |
| `youtube_download` | public.py | |
| `youtube_subscribe` | auth.py | requires client_secret.json |
| `youtube_post_comment` | auth.py | requires client_secret.json |

### Server registration (`.mcp.json` at project root)

The plugin uses `.mcp.json` (the Claude Code plugin-native format) instead of
`.claude/settings.json`. This file is auto-discovered when the plugin is
installed, and `${CLAUDE_PLUGIN_ROOT}` resolves to the plugin directory so the
path works wherever the plugin is installed.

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

### Plugin manifest (`.claude-plugin/plugin.json`)

```json
{
  "name": "youtube-skills",
  "description": "Modular YouTube toolkit: search, transcripts, captions, subtitles, channel info, download, subscribe, and comment — via MCP tools and Claude Code skills.",
  "version": "1.0.0",
  "author": { "name": "wangzhen5161@gmail.com" },
  "license": "MIT",
  "keywords": ["youtube", "yt-dlp", "transcript", "captions", "download", "mcp"]
}
```

Users install from GitHub with:
```
/plugin marketplace add <your-github-org>/youtube-skills
```

Each tool returns a JSON string (for list/dict results) or a plain string (for
download path, success message, error). Errors always start with `"Error:"` or
`"Auth Error:"` so skills can detect and relay them clearly.

---

## 3. Module Changes

### `mcp/utils.py`

- `extract_video_id(url_or_id)` — unchanged; accepts URL or 11-char ID
- `resolve_channel_url(identifier) -> str` — NEW: converts any of the
  following into a yt-dlp-compatible URL:
  - `UC*` channel ID → `https://www.youtube.com/channel/{id}`
  - `@handle` → `https://www.youtube.com/@{handle}`
  - bare name (no `@`, no `UC`) → `https://www.youtube.com/@{name}`

### `mcp/public.py`

**Bug fixes:**
- `get_captions` fallback path: change `for t in data` → `for s in data.snippets`
  (was iterating the FetchedTranscript object directly instead of its snippets)

**Refactored:**
- `get_channel_info_and_latest` replaced by two new functions using the
  yt-dlp Python API (no subprocess):
  - `get_channel_info(identifier: str) -> dict | str`
    Returns: `{channel_id, name, description, subscriber_count, url}`
    where `subscriber_count` is an integer or `null` if not available from yt-dlp
    Accepts: UC* ID, @handle, or bare channel name
  - `get_channel_videos(identifier: str, limit: int = 5) -> list | str`
    Returns: `[{video_id, title, duration}]`
    Accepts: UC* ID, @handle, or bare channel name

**Documented correctly:**
- `search_youtube`: `viewCount` field documented as integer (raw `view_count`
  from yt-dlp), not a formatted string

### `mcp/auth.py`

- `post_comment(video_id, comment_text)`: `video_id` now accepts video URLs
  via `extract_video_id`, not just bare 11-char IDs
- `subscribe_to_channel(channel_id)`: now accepts channel URLs and `@handles`
  via `resolve_channel_url`, not just `UC*` IDs

---

## 4. Skills Format

All 9 skill files follow this structure:

```markdown
---
name: youtube-<skill-name>
description: '<rich trigger description with keyword triggers>'
argument-hint: '<args>'
---

# YouTube: <Title>

One-line summary of what this skill does.

## When to Use
- Use case bullets

## How to Use

Call the `youtube_<tool_name>` MCP tool with these parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| ...       | ...  | ...      | ...     | ...         |

## Output

Description of return value with a JSON example where applicable.

## Error Handling

| Error string | Cause |
|---|---|
| `Error: ...` | ... |
```

### Key requirements per skill file

- `description` frontmatter: keyword-rich, covers all natural-language trigger
  phrases a user might say
- Body: tells Claude exactly which MCP tool to call and with what parameters
- No reference to Python scripts, `uv sync`, or local package installation
- `argument-hint` present for CLI invocation context

### Skill inventory

| Skill | Status | MCP Tool |
|---|---|---|
| youtube-get-transcript | rewrite | `youtube_get_transcript` |
| youtube-get-captions | rewrite | `youtube_get_captions` |
| youtube-get-subtitles | rewrite | `youtube_get_subtitles` |
| youtube-search | rewrite | `youtube_search` |
| youtube-channel-info | complete + rewrite | `youtube_get_channel_info` |
| youtube-channel-videos | NEW | `youtube_get_channel_videos` |
| youtube-download | rewrite | `youtube_download` |
| youtube-subscribe | rewrite | `youtube_subscribe` |
| youtube-post-comment | rewrite | `youtube_post_comment` |

---

## 5. Dependencies

`pyproject.toml` adds `mcp[cli]` to the dependency list. All other existing
dependencies remain (`yt-dlp`, `youtube-transcript-api`, `google-api-python-client`,
`google-auth-oauthlib`, `google-auth-httplib2`).

---

## 6. What Is Removed

- `youtube_skills/` package directory (all code moves to `mcp/`)
- All `skills/*/scripts/` directories and `.py` runner scripts
- `.claude/settings.json` (replaced by `.mcp.json`)
- The old `get_channel_info_and_latest` function (replaced by two functions)

---

## 7. Plugin Distribution

Once pushed to GitHub, users install with:
```
/plugin marketplace add <org>/youtube-skills
```
The plugin is also submittable to `anthropics/claude-plugins-community` for
inclusion in the community marketplace after review.

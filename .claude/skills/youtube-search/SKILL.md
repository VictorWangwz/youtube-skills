---
name: youtube-search
description: 'Search YouTube for videos by keyword and return structured results with IDs, titles, durations, and view counts. Use when you need to find videos on a topic, discover content, or build a list of video IDs for further processing. No authentication required. Keyword triggers: search youtube, find videos, youtube query, video discovery, look up youtube, find videos about.'
argument-hint: '<query> [limit]'
---

# YouTube: Search

Performs a YouTube keyword search and returns structured video metadata. Uses
`yt-dlp` internally — no API key or quota consumed.

## When to Use

- Discover YouTube videos on a topic
- Build a curated list of video IDs for batch transcript extraction
- Research what content exists on a subject
- Feed search results to an LLM for selection or ranking

## Arguments

| Parameter | Type    | Required | Default | Description                          |
|-----------|---------|----------|---------|--------------------------------------|
| `query`   | string  | Yes      | —       | YouTube search query                 |
| `limit`   | integer | No       | `5`     | Maximum number of results to return  |

## Procedure

Call the `youtube_search` MCP tool:

```
youtube_search(query="<query>", limit=<n>)
```

## Output

JSON array of video result objects:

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

Each result contains:
- `id` — 11-character video ID (pass directly to `youtube_get_transcript`, `youtube_download`, etc.)
- `title` — video title
- `link` — full watch URL
- `duration` — formatted duration string
- `view_count` — integer view count (may be `null` for very new videos)

Present results in a readable list. The returned `id` values can be passed directly to
`/youtube-get-transcript`, `/youtube-get-captions`, or `/youtube-download`.

## Error Cases

| Error string | Cause | Action |
|---|---|---|
| `Error: No results found.` | Query returned no matches | Try a different query or broaden search terms |
| `Error: ...` | Network or yt-dlp failure | Report the error message to the user |

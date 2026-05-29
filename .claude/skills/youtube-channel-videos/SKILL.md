---
name: youtube-channel-videos
description: 'Retrieve the most recent public videos from a YouTube channel. Use when you need a list of a channel''s latest uploads for batch processing, monitoring new content, or building a video feed. Accepts UC* channel IDs, @handles, or bare channel names. No authentication required. Keyword triggers: channel videos, latest uploads, recent videos, channel feed, list videos, new videos from channel.'
argument-hint: '<channel_id_or_handle_or_name> [limit]'
---

# YouTube: Get Channel Videos

Retrieves the most recent public videos from a YouTube channel. Returns video
IDs, titles, and durations. Accepts UC* channel IDs, @handles, or bare channel
names. No API key required.

## When to Use

- Fetch the latest uploads from a creator for batch transcript processing
- Monitor a channel for new content
- Build a curated video list from a specific channel
- Get video IDs to feed into `/youtube-get-transcript` or `/youtube-download`

## Arguments

| Parameter    | Type    | Required | Default | Description                                          |
|--------------|---------|----------|---------|------------------------------------------------------|
| `identifier` | string  | Yes      | —       | UC* channel ID, @handle (e.g. `@MrBeast`), or name |
| `limit`      | integer | No       | `5`     | Maximum number of videos to return                  |

## Procedure

Call the `youtube_get_channel_videos` MCP tool:

```
youtube_get_channel_videos(identifier="<id_or_handle_or_name>", limit=<n>)
```

## Output

JSON array of recent video objects:

```json
[
  {
    "video_id": "dQw4w9WgXcQ",
    "title": "Rick Astley - Never Gonna Give You Up (Official Music Video)",
    "duration": "3:32"
  },
  {
    "video_id": "xvFZjo5PgG0",
    "title": "Rick Astley - Together Forever",
    "duration": "3:29"
  }
]
```

Fields:
- `video_id` — 11-character video ID (pass directly to other YouTube tools)
- `title` — video title
- `duration` — formatted duration string (e.g. `"3:32"`, `"1:22:45"`)

The `video_id` values can be passed directly to `youtube_get_transcript`,
`youtube_get_captions`, `youtube_download`, etc.

## Error Cases

| Error string | Cause | Action |
|---|---|---|
| `Error: No videos found for '...'` | Channel has no public uploads or identifier is wrong | Try the @handle or UC* ID instead |
| `Error: ...` | Network or yt-dlp failure | Report the error to the user |

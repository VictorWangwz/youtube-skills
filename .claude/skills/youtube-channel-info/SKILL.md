---
name: youtube-channel-info
description: 'Retrieve metadata for a YouTube channel: name, description, subscriber count, and channel URL. Use when you need to look up a channel profile or verify channel details before processing its videos. Accepts UC* channel IDs, @handles, or bare channel names. No authentication required. Keyword triggers: channel info, channel metadata, subscriber count, channel description, youtube channel lookup, @handle info.'
argument-hint: '<channel_id_or_handle_or_name>'
---

# YouTube: Get Channel Info

Retrieves metadata for a YouTube channel including name, description,
subscriber count, and canonical URL. Accepts UC* channel IDs, @handles, or
bare channel names. No API key required.

## When to Use

- Look up a channel's profile before subscribing or processing its videos
- Verify a channel's identity given an @handle or name
- Display channel metadata to a user
- Get the canonical channel ID for use with other tools

## Arguments

| Parameter    | Type   | Required | Description                                          |
|--------------|--------|----------|------------------------------------------------------|
| `identifier` | string | Yes      | UC* channel ID, @handle (e.g. `@MrBeast`), or name |

## Procedure

Call the `youtube_get_channel_info` MCP tool:

```
youtube_get_channel_info(identifier="<id_or_handle_or_name>")
```

## Output

JSON object with channel metadata:

```json
{
  "channel_id": "UCX6OQ3DkcsbYNE6dos8o2Lg",
  "name": "MrBeast",
  "description": "SUBSCRIBE FOR A COOKIE\n\n...",
  "subscriber_count": 320000000,
  "url": "https://www.youtube.com/channel/UCX6OQ3DkcsbYNE6dos8o2Lg"
}
```

Fields:
- `channel_id` — 24-character UC* ID (use this with other tools for reliability)
- `name` — channel display name
- `description` — channel description (up to 500 characters)
- `subscriber_count` — integer subscriber count, or `null` if hidden
- `url` — canonical channel URL

## Error Cases

| Error string | Cause | Action |
|---|---|---|
| `Error: No channel found for '...'` | Identifier didn't match a channel | Try using the exact @handle or UC* ID |
| `Error: ...` | Network or yt-dlp failure | Report the error to the user |

---
name: youtube-get-captions
description: 'Retrieve auto-generated or manually uploaded captions for a YouTube video, including non-speech sound indicators like [Music] or [Applause]. Use for accessibility analysis, sound event detection, or when you need richer caption context beyond plain transcripts. Accepts any YouTube URL or video ID. No authentication required. Keyword triggers: captions, CC, closed captions, auto-generated, music markers, sound indicators, accessibility, applause.'
argument-hint: '<youtube_url_or_video_id>'
---

# YouTube: Get Captions

Retrieves captions for a YouTube video. Prefers auto-generated tracks (which
include non-speech markers such as `[Music]`, `[Applause]`, `[Laughter]`) and
falls back to manually uploaded English captions. No API key required.

## When to Use

- Analyse audio events alongside speech (sound design, music placement)
- Accessibility review — check what hearing-impaired viewers see
- When you need `[Music]` or `[Applause]` markers that plain transcripts omit
- Distinguish between human-curated and auto-generated caption content

## Arguments

| Parameter  | Type   | Required | Description                                |
|------------|--------|----------|--------------------------------------------|
| `video_id` | string | Yes      | YouTube video URL or 11-character video ID |

## Procedure

Call the `youtube_get_captions` MCP tool:

```
youtube_get_captions(video_id="<url_or_id>")
```

## Fallback Priority

1. Auto-generated captions (`is_generated=True`) — preferred (includes non-speech markers)
2. Manually uploaded English captions

## Output

JSON array of caption segments:

```json
[
  {"text": "[Music]", "start": 0.0, "duration": 3.0},
  {"text": "We're no strangers to love", "start": 3.0, "duration": 2.5}
]
```

Non-speech markers appear as `[Music]`, `[Applause]`, `[Laughter]`, etc.

## Error Cases

| Error string | Cause | Action |
|---|---|---|
| `Error: Transcripts are disabled...` | Video owner disabled captions | Inform user |
| `Error: No captions found...` | No caption track exists | Inform user; `youtube-get-transcript` may still work |
| `Error: '...' is not a valid...` | Invalid URL or ID format | Ask user for the correct URL or ID |

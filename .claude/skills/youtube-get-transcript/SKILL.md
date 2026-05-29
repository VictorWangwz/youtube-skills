---
name: youtube-get-transcript
description: 'Retrieve the full text transcript of a YouTube video with timestamps. Use for summarizing video content, extracting quotes, searching within spoken dialogue, or feeding video text into an LLM pipeline. Accepts any YouTube URL or 11-character video ID. No authentication required. Keyword triggers: transcript, video text, spoken words, youtube summarize, extract dialogue, captions text.'
argument-hint: '<youtube_url_or_video_id>'
---

# YouTube: Get Transcript

Retrieves the default text transcript of a YouTube video with timestamps.
No Google API key or OAuth required.

## When to Use

- Summarize or analyze a YouTube video's content
- Extract spoken text for search or LLM ingestion
- Quote specific timestamps from a video
- Build a RAG pipeline over video content

## Arguments

| Parameter  | Type   | Required | Description                                      |
|------------|--------|----------|--------------------------------------------------|
| `video_id` | string | Yes      | YouTube video URL or 11-character video ID       |

## Procedure

Call the `youtube_get_transcript` MCP tool:

```
youtube_get_transcript(video_id="<url_or_id>")
```

The tool accepts either a full YouTube URL (any format) or a bare 11-character video ID.

## Output

JSON array of transcript segments:

```json
[
  {"text": "Never gonna give you up", "start": 0.0, "duration": 4.5},
  {"text": "Never gonna let you down", "start": 4.5, "duration": 3.2}
]
```

Each segment contains:
- `text` — the spoken text
- `start` — start time in seconds from the beginning of the video
- `duration` — segment duration in seconds

Present the transcript in a readable format. If the user asked for a summary, analyze the full text.

## Error Cases

| Error string | Cause | Action |
|---|---|---|
| `Error: Transcripts are disabled...` | Video owner disabled transcripts | Inform user; suggest `youtube-get-captions` instead |
| `Error: No transcript found...` | No transcript exists for this video | Inform user |
| `Error: '...' is not a valid...` | Invalid URL or ID format | Ask user for the correct URL or ID |

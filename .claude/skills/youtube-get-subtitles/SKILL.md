---
name: youtube-get-subtitles
description: 'Retrieve machine-translated subtitles for a YouTube video in any supported language. Use when you need a video transcript in a language other than the original — for multilingual content pipelines, localisation checks, or cross-language research. Accepts any YouTube URL or video ID plus a BCP-47 language code. No authentication required. Keyword triggers: translate subtitles, multilingual, localization, foreign language, zh-Hans, Spanish subtitles, French transcript.'
argument-hint: '<youtube_url_or_video_id> <language_code>'
---

# YouTube: Get Subtitles

Retrieves machine-translated subtitles for a YouTube video in the specified
target language. Uses YouTube's built-in translation service — no API key or
quota consumed.

## When to Use

- Get video content in a non-English language
- Multilingual content pipelines or localisation reviews
- Cross-language research over video corpora
- Provide subtitles to viewers in a different language

## Arguments

| Parameter              | Type   | Required | Description                                        |
|------------------------|--------|----------|----------------------------------------------------|
| `video_id`             | string | Yes      | YouTube video URL or 11-character video ID         |
| `target_language_code` | string | Yes      | BCP-47 code: `zh-Hans`, `es`, `fr`, `ja`, `de` … |

### Common Language Codes

| Code | Language |
|------|----------|
| `zh-Hans` | Simplified Chinese |
| `zh-Hant` | Traditional Chinese |
| `es` | Spanish |
| `fr` | French |
| `de` | German |
| `ja` | Japanese |
| `ko` | Korean |
| `pt` | Portuguese |
| `ar` | Arabic |
| `hi` | Hindi |

## Procedure

Call the `youtube_get_subtitles` MCP tool:

```
youtube_get_subtitles(video_id="<url_or_id>", target_language_code="<code>")
```

## Output

JSON array of translated subtitle segments:

```json
[
  {"text": "永远不会放弃你", "start": 0.0, "duration": 4.5},
  {"text": "永远不会让你失望", "start": 4.5, "duration": 3.2}
]
```

## Notes

- Translation is performed by YouTube's own machine translation service, not an LLM.
- Quality varies by language pair — common languages (Spanish, French, German) are generally accurate.
- If the video has no English transcript, the first available transcript language is used as the source.

## Error Cases

| Error string | Cause | Action |
|---|---|---|
| `Error: Transcripts are disabled...` | Video owner disabled captions | Inform user |
| `Error: No transcript found...` | No source transcript available | Inform user |
| `Error: '...' is not a valid...` | Invalid URL or ID format | Ask user for the correct URL or ID |

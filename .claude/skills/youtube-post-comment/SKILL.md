---
name: youtube-post-comment
description: 'Post a top-level comment on a YouTube video on behalf of the authenticated user. Use when an agent needs to interact with video content by leaving feedback, test comment moderation pipelines, or automate community engagement. Accepts any YouTube URL or video ID. Requires OAuth2 authentication via client_secret.json. Keyword triggers: post comment, leave comment, youtube comment, add comment, write comment on video.'
argument-hint: '<youtube_url_or_video_id> "<comment_text>"'
---

# YouTube: Post Comment

Posts a top-level public comment on a YouTube video as the authenticated user,
using the YouTube Data API v3 `commentThreads.insert` endpoint. Accepts full
YouTube URLs or bare video IDs. Requires OAuth2 authentication.

## When to Use

- Post automated or agent-generated comments on videos
- Test comment moderation or community management pipelines
- Provide feedback on a video as part of an agent workflow
- Automate community engagement for a managed channel

## Prerequisites

Requires OAuth2 authentication. Complete this setup once before first use:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create (or select) a project → Enable **YouTube Data API v3**
3. APIs & Services → Credentials → **Create OAuth 2.0 Client ID** → Desktop app
4. Download the JSON → rename to `client_secret.json`
5. Place `client_secret.json` in the project working directory

On first run, a browser consent screen opens. Credentials cache to
`credentials.json` for all subsequent runs.

**Required scope:** `https://www.googleapis.com/auth/youtube.force-ssl`

## Arguments

| Parameter      | Type   | Required | Description                                         |
|----------------|--------|----------|-----------------------------------------------------|
| `video_id`     | string | Yes      | YouTube video URL or 11-character video ID          |
| `comment_text` | string | Yes      | Plain-text content of the comment to post           |

## Procedure

Call the `youtube_post_comment` MCP tool:

```
youtube_post_comment(video_id="<url_or_id>", comment_text="<text>")
```

## Output

Success string with comment ID and a direct link to the posted comment:

```
Comment posted. ID: UgxABC123.... URL: https://www.youtube.com/watch?v=dQw4w9WgXcQ&lc=UgxABC123...
```

## Notes

- Comments are posted as top-level threads, not as replies to existing comments.
- Markdown and HTML are not rendered — plain text only.
- The comment appears immediately if the channel has no moderation queue.

## Error Cases

| Error string | Cause | Action |
|---|---|---|
| `Auth Error: OAuth2 client secret file '...' not found.` | Missing `client_secret.json` | Guide user through OAuth2 setup above |
| `Error: HttpError 403 — commentsDisabled` | Video owner disabled comments | Inform user; cannot post to this video |
| `Error: HttpError 400 — processingFailure` | Invalid video ID or transient API error | Verify the video ID and retry |
| `Error: '...' is not a valid...` | Invalid URL or ID format | Ask user for the correct URL or ID |

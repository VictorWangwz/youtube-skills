---
name: youtube-subscribe
description: 'Subscribe the authenticated Google/YouTube user to a YouTube channel. Use when an agent needs to follow a channel on behalf of a user. Accepts UC* channel IDs, @handles, channel URLs, or bare channel names. Requires OAuth2 authentication via client_secret.json. Keyword triggers: subscribe channel, follow youtube, youtube subscription, add subscription, subscribe to @handle.'
argument-hint: '<channel_id_or_handle_or_url>'
---

# YouTube: Subscribe to Channel

Subscribes the authenticated YouTube account to a specified channel using the
official YouTube Data API v3. Accepts UC* channel IDs, @handles, full channel
URLs, or bare channel names. Requires OAuth2 authentication.

## When to Use

- Subscribe a user's account to a channel programmatically
- Automate channel following as part of an onboarding workflow
- An agent needs to follow content creators on behalf of the user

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

| Parameter            | Type   | Required | Description                                                        |
|----------------------|--------|----------|--------------------------------------------------------------------|
| `channel_identifier` | string | Yes      | UC* ID, @handle, channel URL, or channel name                     |

## Procedure

Call the `youtube_subscribe` MCP tool:

```
youtube_subscribe(channel_identifier="<identifier>")
```

## Output

Success confirmation:

```
Successfully subscribed to channel 'UCX6OQ3DkcsbYNE6dos8o2Lg'. Subscription ID: ABc123...
```

## Error Cases

| Error string | Cause | Action |
|---|---|---|
| `Auth Error: OAuth2 client secret file '...' not found.` | Missing `client_secret.json` | Guide user through OAuth2 setup above |
| `Error: HttpError 400 — subscriptionDuplicate` | Already subscribed to this channel | Inform user they are already subscribed |
| `Error: HttpError 403 — forbidden` | Insufficient OAuth scope or API disabled | Check API is enabled in Google Cloud Console |
| `Error: Could not resolve a channel ID for '...'` | Identifier couldn't be resolved | Try with the exact @handle or UC* ID |

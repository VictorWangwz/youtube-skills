---
name: youtube-download
description: 'Download a YouTube video as MP4 or extract audio as MP3 to ./downloads/. Use when you need the media file itself — for offline processing, audio transcription with Whisper, video analysis, or archiving. No authentication required. Audio extraction requires FFmpeg. Keyword triggers: download youtube, save video, extract audio, yt-dlp, mp4, mp3, offline video, whisper transcribe, archive video.'
argument-hint: '<youtube_url> [video|audio]'
---

# YouTube: Download Video / Audio

Downloads a YouTube video or extracts its audio to `./downloads/` using
`yt-dlp`. No API key required. Audio extraction (MP3) requires FFmpeg.

## When to Use

- Download a video for offline processing or archiving
- Extract audio for transcription with Whisper or similar tools
- Obtain the highest-quality video+audio combined stream
- Build local media datasets from YouTube content

## Arguments

| Parameter | Type   | Required | Default   | Description                                              |
|-----------|--------|----------|-----------|----------------------------------------------------------|
| `url`     | string | Yes      | —         | Full YouTube video URL                                   |
| `format`  | string | No       | `"video"` | `"video"` for best quality MP4, or `"audio"` for MP3   |

## Procedure

Call the `youtube_download` MCP tool:

```
youtube_download(url="<youtube_url>", format="video")   # or format="audio"
```

## FFmpeg Requirement (Audio Only)

Audio extraction (`format="audio"`) requires FFmpeg. Install it once:

- **Windows:** `winget install ffmpeg`
- **macOS:** `brew install ffmpeg`
- **Linux:** `sudo apt install ffmpeg`

If FFmpeg is missing and `format="audio"` is requested, the tool will return an error.

## Output

Absolute path to the downloaded file:

```
C:\Users\wangz\project\youtube-skills\downloads\Rick Astley - Never Gonna Give You Up.mp4
```

Files are saved to `./downloads/` relative to the project working directory.
The directory is created automatically if it doesn't exist.

## Notes

- Video: `bestvideo+bestaudio` merged into MP4 (best available quality)
- Audio: `bestaudio` extracted to MP3 at 192 kbps (requires FFmpeg)
- Filenames use the video title and may contain special characters
- Downloads can be slow for long videos — inform the user to expect a wait

## Error Cases

| Error string | Cause | Action |
|---|---|---|
| `Error: ...ffmpeg...` | FFmpeg not installed | Direct user to install FFmpeg |
| `Error: ...` | Network, yt-dlp, or format error | Report the full error to the user |

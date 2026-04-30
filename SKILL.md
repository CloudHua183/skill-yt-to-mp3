---
name: yt-to-mp3
description: Download a YouTube video or playlist and extract its audio as MP3. Use when the user pastes a YouTube URL (single video or playlist) and wants the audio extracted as MP3 files. Handles both single-video and playlist URLs. Also use for any YouTube-to-audio conversion task.
---

# yt-to-mp3

Downloads a YouTube video or playlist and extracts the audio track as high-quality MP3 file(s) using `yt-dlp` + `ffmpeg`.

## Workflow

1. **Receive YouTube URL** from user (single video or playlist)
2. **Run extraction script**:
   ```bash
   python3 /Users/cloudhuamacmini/.openclaw/skills/yt-to-mp3/scripts/extract_mp3.py "<YouTube-URL>"
   ```
3. **Report output path(s)** to user

## Output

**Single video:**
- MP3 saved to: `~/Downloads/yt-mp3/<video-title>-<video-id>.mp3`

**Playlist:**
- MP3 files saved to: `~/Downloads/yt-mp3/`
- Progress shown per video (total items reported by yt-dlp)
- Already-downloaded files are skipped on re-run
- After each successful extraction, appends to:
  `~/Downloads/yt-mp3/<playlist-title>.md`
  with format:
  ```
  - **來源影片標題** (`video-id`)
    → `輸出檔名.mp3`
  ```
- ⚠️ Full playlist extraction (37 items @ ~1.5min each) takes ~55 minutes

## Supported URL types

- Single video: `https://www.youtube.com/watch?v=...`
- Short URL: `https://youtu.be/...`
- Playlist: `https://www.youtube.com/playlist?list=...`

## Requirements

- `yt-dlp`: `brew install yt-dlp`
- `ffmpeg`: `/opt/homebrew/bin/ffmpeg` (pre-installed via Homebrew)
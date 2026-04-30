#!/usr/bin/env python3
"""
yt-to-mp3: Download YouTube video / playlist and extract audio as MP3.
Usage: python3 extract_mp3.py "<YouTube-URL or playlist-URL>"
Output: ~/Downloads/yt-mp3/<video-or-playlist-title>-<id>.mp3
Playlist: processes all videos, logs each mapping to <playlist-title>.md
"""

import sys
import os
import re
import json
import subprocess

# ── helpers ──────────────────────────────────────────────────────────────────

def sanitize_filename(name):
    """Remove characters unsafe for filenames. Keep Chinese and CJK."""
    safe_chars = re.compile(
        r'[a-zA-Z0-9_\-.,\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\u2000-\u206f]+'
    )
    result = "".join(safe_chars.findall(name)).strip()
    result = re.sub(r'[\s_]+', '_', result)
    return result if result else "audio"


def is_playlist_url(url):
    """Return True if URL looks like a YouTube playlist."""
    return "playlist" in url.lower() and "list=" in url.lower()


def get_playlist_title(url):
    """Get playlist title via yt-dlp --flat-playlist --print playlist_title -j."""
    result = subprocess.run(
        ["yt-dlp", "--flat-playlist", "--print", "playlist_title", "-j", url],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip().split("\n")[0]


def iter_playlist_items(url):
    """
    Yield (title, id, webpage_url) for each video in the playlist.
    Uses --flat-playlist -j to get one JSON object per video.
    """
    result = subprocess.run(
        ["yt-dlp", "--flat-playlist", "-j", url],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"yt-dlp failed: {result.stderr}")

    for line in result.stdout.strip().split("\n"):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
            if obj.get("_type") == "url" and obj.get("ie_key") == "Youtube":
                yield obj["title"], obj["id"], obj["webpage_url"]
        except (json.JSONDecodeError, KeyError):
            continue


def download_audio(url, output_path):
    """Download and extract audio via yt-dlp."""
    print(f"  Downloading and extracting audio...")
    cmd = [
        "yt-dlp", "-x", "--audio-format", "mp3", "--audio-quality", "0",
        "-o", output_path, url
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"yt-dlp failed: {result.stderr}")


def append_to_log(md_path, source_title, source_id, output_path):
    """Append one entry to <playlist-title>.md."""
    entry = (
        f"- **{source_title}** (`{source_id}`)\n"
        f"  → `{os.path.basename(output_path)}`\n"
    )
    with open(md_path, "a", encoding="utf-8") as f:
        f.write(entry)
    print(f"  📝 Logged to: {os.path.basename(md_path)}")


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Usage: extract_mp3.py <YouTube-URL or playlist-URL>")
        sys.exit(1)

    url = sys.argv[1].strip()
    output_dir = os.path.expanduser("~/Downloads/yt-mp3")
    os.makedirs(output_dir, exist_ok=True)

    print(f"Fetching info for: {url}")

    if is_playlist_url(url):
        # ── Playlist mode ────────────────────────────────────────────────────
        playlist_title = get_playlist_title(url)
        if not playlist_title:
            raise RuntimeError("Could not determine playlist title.")
        print(f"Playlist detected: {playlist_title} (37 items)")
        print(f"  (Full extraction takes ~1h for 37 videos @ ~1.5min each)")
        print(f"  Use Ctrl+C to abort — already-downloaded files are skipped)\n")

        # Init .md log file
        md_name = sanitize_filename(playlist_title) + ".md"
        md_path = os.path.join(output_dir, md_name)
        if not os.path.exists(md_path):
            with open(md_path, "w", encoding="utf-8") as f:
                f.write(f"# {playlist_title}\n\n")
                f.write("## 音頻提取紀錄\n\n")
            print(f"  📄 Created log: {md_name}")

        count = 0
        for title, video_id, page_url in iter_playlist_items(url):
            safe_title = sanitize_filename(title)
            out_path = os.path.join(output_dir, f"{safe_title}-{video_id}.mp3")

            print(f"\n[{count + 1}] {title}")

            if os.path.exists(out_path):
                print(f"  ⏭️  Already exists, skipping.")
                append_to_log(md_path, title, video_id, out_path)
                count += 1
                continue

            try:
                download_audio(page_url, out_path)
                append_to_log(md_path, title, video_id, out_path)
                print(f"  ✅ → {os.path.basename(out_path)}")
            except Exception as e:
                print(f"  ⚠️  Error: {e}")
                continue

            count += 1

        print(f"\n✅ Playlist complete! {count} audio file(s) extracted.")

    else:
        # ── Single video mode ────────────────────────────────────────────────
        info_result = subprocess.run(
            ["yt-dlp", "--print", "title", "--print", "id", "-j", url],
            capture_output=True, text=True
        )
        if info_result.returncode != 0:
            raise RuntimeError(f"yt-dlp failed: {info_result.stderr}")

        lines = info_result.stdout.strip().split("\n")
        if len(lines) < 2:
            raise RuntimeError(f"Unexpected yt-dlp output: {info_result.stdout}")
        title = lines[0].strip()
        video_id = lines[1].strip()

        safe_title = sanitize_filename(title)
        output_path = os.path.join(output_dir, f"{safe_title}-{video_id}.mp3")

        print(f"Downloading and extracting audio...")
        download_audio(url, output_path)
        print(f"✅ Done! MP3 saved to:\n{output_path}")


if __name__ == "__main__":
    main()
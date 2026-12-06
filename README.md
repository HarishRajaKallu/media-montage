# media-montage

A [Claude Code](https://claude.com/claude-code) skill that turns a folder of photos and video clips plus a music track into a beat-synced MP4 montage — ready for Reels, Shorts, TikTok or YouTube.

## Features

- **Beat-synced cuts** — detects the song's tempo and cuts on every bar (4 beats).
- **Mixed media** — photos (`.jpg`, `.jpeg`, `.png`, `.webp`) and videos (`.mp4`, `.mov`, `.avi`, `.mkv`).
- **Vertical or horizontal** — 9:16 (1080×1920, default) or 16:9 (1920×1080).
- **Smart framing** — center-crops everything to fill the frame; fixes phone photo rotation from EXIF.
- **Chronological order** — photos sorted by EXIF capture date, everything else by filename.
- **Subtle motion** — slow Ken Burns zoom on still photos.

## Install

```bash
git clone https://github.com/HarishRajaKallu/media-montage ~/.claude/skills/media-montage
pip install moviepy librosa pillow numpy
```

Requires Python 3.9+ and MoviePy 2.x (FFmpeg is bundled via `imageio-ffmpeg`).

## Usage

### In Claude Code

Just ask:

> Make a montage from the photos in `./trip` with `song.mp3`

> Create a 16:9 recap video from these clips and this track

### Standalone

```bash
python scripts/build.py --media ./photos ./clips/intro.mp4 --audio song.mp3 --format 9:16 --out ./montage.mp4
```

| Option     | Description                                  | Default          |
|------------|----------------------------------------------|------------------|
| `--media`  | One or more folders and/or files             | *required*       |
| `--audio`  | Music track (`.mp3`, `.wav`, `.m4a`)         | *required*       |
| `--format` | `9:16` or `16:9`                             | `9:16`           |
| `--out`    | Output path                                  | `./montage.mp4`  |

Output:

```
DONE | ./montage.mp4 | 24.3s | 120 BPM | 12 clips
```

## How it works

1. Collects and sorts media files.
2. Analyzes the first 90 s of the audio with `librosa` to find beats and tempo.
3. Gives each clip one bar of duration (min 0.8 s); falls back to a fixed length if the song has too few bars.
4. Crops/resizes every item to the target frame, mutes video clips, and joins them.
5. Lays the music under the video and exports H.264/AAC at 30 fps.

## Notes

- Needs at least 2 media files.
- Video clips are trimmed to their slot length and their original audio is removed.
- The video length follows the number of clips; the song is trimmed to match.

## License

[MIT](LICENSE)

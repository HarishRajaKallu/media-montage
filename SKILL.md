---
name: media-montage
description: Build a beat-synced MP4 montage from mixed photos and video clips plus an audio track. Trigger on montage, recap video, or reel with photos/videos and music.
---

# Rules
- No explanations, preambles, or filler. Output status lines only.
- Never inspect media files with vision or write custom FFmpeg commands. Always run scripts/build.py.

# Steps
1. Verify inputs: at least 2 media files (.jpg, .png, .webp, .mp4, .mov) + 1 audio file (.mp3, .wav, .m4a). If missing, reply ONLY: Missing: [photos/videos | audio].
2. Format: use 9:16 unless user specifies 16:9.
3. Execute: python scripts/build.py --media "<DIR_OR_FILES>" --audio "<AUDIO>" --format "<9:16|16:9>" --out "./montage.mp4" (If ModuleNotFoundError, run pip install -q moviepy librosa pillow numpy and retry once.)
4. Reply ONLY with the script's stdout line and ./montage.mp4 path.

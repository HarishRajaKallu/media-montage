import argparse, os, glob, numpy as np, librosa
from PIL import Image, ExifTags
from moviepy import ImageClip, VideoFileClip, concatenate_videoclips, AudioFileClip

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
VID_EXT = {".mp4", ".mov", ".avi", ".mkv"}

def sort_key(path):
    if os.path.splitext(path)[1].lower() in IMG_EXT:
        try:
            exif = Image.open(path)._getexif()
            if exif:
                for k, v in exif.items():
                    if ExifTags.TAGS.get(k) == "DateTimeOriginal":
                        return str(v)
        except Exception:
            pass
    return os.path.basename(path)

def crop_resize_img(path, tw, th, tmp, idx):
    img = Image.open(path).convert("RGB")
    try:
        exif = dict(img._getexif().items())
        rot = {3: 180, 6: 270, 8: 90}.get(exif.get(274))
        if rot:
            img = img.rotate(rot, expand=True)
    except Exception:
        pass
    sw, sh = img.size
    tr, sr = tw / th, sw / sh
    if sr > tr:
        nw = int(sh * tr)
        img = img.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
    else:
        nh = int(sw / tr)
        img = img.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
    out = os.path.join(tmp, f"p_{idx:03d}.jpg")
    img.resize((tw, th), Image.Resampling.LANCZOS).save(out, quality=92)
    return out

def fit_video(clip, tw, th, dur):
    clip = clip.without_audio().subclipped(0, min(clip.duration, dur))
    sw, sh = clip.size
    tr, sr = tw / th, sw / sh
    if sr > tr:
        clip = clip.resized(height=th)
        nw = clip.w
        clip = clip.cropped(x1=(nw - tw) // 2, x2=(nw - tw) // 2 + tw)
    else:
        clip = clip.resized(width=tw)
        nh = clip.h
        clip = clip.cropped(y1=(nh - th) // 2, y2=(nh - th) // 2 + th)
    return clip

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--media", nargs="+", required=True)
    p.add_argument("--audio", required=True)
    p.add_argument("--format", default="9:16", choices=["9:16", "16:9"])
    p.add_argument("--out", default="./montage.mp4")
    a = p.parse_args()

    tw, th = (1080, 1920) if a.format == "9:16" else (1920, 1080)
    files = []
    for m in a.media:
        if os.path.isdir(m):
            files.extend(glob.glob(os.path.join(m, "*")))
        else:
            files.append(m)
    files = sorted(
        [f for f in set(files) if os.path.splitext(f)[1].lower() in IMG_EXT | VID_EXT],
        key=sort_key
    )
    if len(files) < 2:
        raise SystemExit("ERROR: Need >= 2 valid media files.")

    y, sr = librosa.load(a.audio, duration=90)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    bpm = float(np.atleast_1d(tempo)[0])
    bars = librosa.frames_to_time(beats, sr=sr)[::4]
    if len(bars) < len(files) + 1:
        durs = [max(1.5, 240.0 / max(bpm, 60.0))] * len(files)
    else:
        durs = [max(0.8, bars[i + 1] - bars[i]) for i in range(len(files))]

    tmp = "./_montage_tmp"
    os.makedirs(tmp, exist_ok=True)
    clips = []
    for i, (f, d) in enumerate(zip(files, durs)):
        ext = os.path.splitext(f)[1].lower()
        if ext in IMG_EXT:
            c_path = crop_resize_img(f, tw, th, tmp, i)
            clips.append(ImageClip(c_path).with_duration(d).resized(lambda t, d=d: 1 + 0.04 * (t / d)))
        else:
            clips.append(fit_video(VideoFileClip(f), tw, th, d))

    vid = concatenate_videoclips(clips, method="compose")
    aud = AudioFileClip(a.audio).subclipped(0, vid.duration)
    vid.with_audio(aud).write_videofile(a.out, fps=30, codec="libx264", audio_codec="aac", logger=None)

    for f in glob.glob(os.path.join(tmp, "*")):
        os.remove(f)
    os.rmdir(tmp)
    print(f"DONE | {a.out} | {vid.duration:.1f}s | {bpm:.0f} BPM | {len(files)} clips")

if __name__ == "__main__":
    main()

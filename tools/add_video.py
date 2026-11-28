#!/usr/bin/env python3
"""Add (or replace) a practice video in this repo and update manifest.json.

    /usr/bin/python3 tools/add_video.py \
        --file ~/path/to/ㅅㅈㅊ-drill.mp4 \
        --name "ㅅㅈㅊ-g2-yuna-v1" \
        --title "ㅅ · ㅈ · ㅊ 混淆練習" \
        --tags "ㅅㅈㅊ,子音" --voice "Yuna" --gap 2.0 \
        --source "KRChar/code/make_confusable_drill.py --gap-clip 2 --gap-set 3"

It copies the mp4 into videos/, writes a poster (a frame 10 % in, since frame 0
is black), measures duration and size, and upserts the entry in manifest.json.
Existing entries are matched by `name`; pass --force to overwrite one.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "manifest.json")


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True).stdout.strip()
    return round(float(out), 2)


def make_poster(video, poster_path, duration):
    # 10 % in, but never in the first 0.5 s (the first card starts silent)
    at = max(0.8, min(duration * 0.10, duration - 0.2))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{at:.2f}", "-i", video,
                    "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "4", poster_path], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="source mp4")
    ap.add_argument("--name", required=True, help="file stem, Korean allowed: ㅅㅈㅊ-g2-yuna-v1")
    ap.add_argument("--title", required=True)
    ap.add_argument("--tags", default="", help="comma separated")
    ap.add_argument("--voice", default="")
    ap.add_argument("--gap", type=float, default=None, help="silence between clips, seconds")
    ap.add_argument("--source", default="", help="command that produced the video")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    src = os.path.expanduser(args.file)
    if not os.path.exists(src):
        sys.exit(f"no such file: {src}")

    name = args.name.strip()
    if "/" in name or name.endswith(".mp4"):
        sys.exit("--name must be a bare stem, without .mp4 or slashes")

    os.makedirs(os.path.join(ROOT, "videos"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "posters"), exist_ok=True)

    rel_video = f"videos/{name}.mp4"
    rel_poster = f"posters/{name}.jpg"
    dst_video = os.path.join(ROOT, rel_video)
    dst_poster = os.path.join(ROOT, rel_poster)

    entries = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else []
    existing = [e for e in entries if e.get("name") == name]
    if existing and not args.force:
        sys.exit(f"'{name}' already in manifest — pass --force to replace it")

    subprocess.run(["cp", src, dst_video], check=True)
    duration = probe(dst_video)
    make_poster(dst_video, dst_poster, duration)

    entry = {
        "name": name,
        "title": args.title,
        "tags": [t.strip() for t in args.tags.split(",") if t.strip()],
        "voice": args.voice,
        "gap": args.gap,
        "duration": duration,
        "size": os.path.getsize(dst_video),
        "sha256": hashlib.sha256(open(dst_video, "rb").read()).hexdigest()[:16],
        "file": rel_video,
        "poster": rel_poster,
        "source": args.source,
        "created": subprocess.run(["date", "+%Y-%m-%d"], capture_output=True, text=True).stdout.strip(),
    }

    entries = [e for e in entries if e.get("name") != name] + [entry]
    entries.sort(key=lambda e: (e.get("created", ""), e.get("name", "")), reverse=True)
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(entries, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print(f"added {rel_video}  ({duration:.1f}s, {entry['size']/1048576:.1f} MB)")
    print(f"poster {rel_poster}")
    print(f"manifest now has {len(entries)} entries")
    print("\nnext: git add -A && git commit -m 'Add '{}'' && git push".format(name))


if __name__ == "__main__":
    main()

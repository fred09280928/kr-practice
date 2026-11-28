# kr-practice

Practice videos for Korean Dubeolsik drills (and whatever comes next): black screen, one white
character per clip, a fixed silence after each so you can repeat aloud.

**Watch:** <https://fred09280928.github.io/kr-practice/>

## What is here

```
index.html      video wall — filters by tag, poster per card, click to play
manifest.json   the list the page reads (one object per video)
videos/         the mp4 files themselves
posters/        one frame per video, so the wall loads without downloading video
tools/add_video.py   adds a video + poster + manifest entry in one go
```

Videos are served by **GitHub Pages**, which answers range requests
(`206 Partial Content`), so players can seek and start before the file is fully
downloaded. Do not link them through `raw.githubusercontent.com`: it serves
`Content-Type: text/plain` with `X-Content-Type-Options: nosniff` and the
browser refuses to play it.

## Adding a video

```sh
/usr/bin/python3 tools/add_video.py \
  --file ~/path/to/ㅅㅈㅊ-drill.mp4 \
  --name "ㅅㅈㅊ-g2-yuna-v1" \
  --title "ㅅ · ㅈ · ㅊ 混淆練習" \
  --tags "ㅅㅈㅊ,子音" --voice "Yuna" --gap 2.0 \
  --source "KRChar/code/make_confusable_drill.py --gap-clip 2 --gap-set 3"
```

It copies the mp4 to `videos/`, grabs a poster 10 % into the video (frame 0 is
black), measures duration/size/sha, and upserts the entry in `manifest.json`.
`--force` replaces an existing entry of the same name. Then:

```sh
git add -A && git commit -m 'Add <name>' && git push
```

Pages rebuilds in about a minute. Check the result:

```sh
curl -s -o /dev/null -D- -r 0-99 \
  "https://fred09280928.github.io/kr-practice/videos/%E3%85%85%E3%85%88%E3%85%8A-g2-yuna-v1.mp4" | grep -i "206\|content-type"
```

## Conventions

- **Every page carries a top-left 🏠 link back to the portal**
  (`https://fred09280928.github.io/`). It is how these pages are found again;
  do not ship a new page without it.

- File names are `<topic>-g<gap>-<voice>-v<n>.mp4`, Korean allowed.
  Titles and tags (also Korean) live in `manifest.json`, which the page renders.
- Bump `-v2`, `-v3` … for a re-encode instead of overwriting, so an old practice
  run never changes under a bookmark. (`--force` overwriting is fine only while
  nobody has linked to it.)
- Videos are h264 + AAC with `+faststart` (moov atom first) — required for
  progressive playback over HTTP.

## Limits

- GitHub rejects files over 100 MB (warns above 50 MB); a Pages site should stay
  under 1 GB. A three-minute character-card drill is ~1.2 MB, so hundreds fit.
- Never use git LFS for these: the free allowance is 1 GB storage / 1 GB
  bandwidth per month — one month of viewing would exhaust it.
- If the set ever outgrows this repo, move the mp4s to GitHub Releases (2 GB per
  asset, outside git history) and keep `manifest.json` pointing at those URLs; the
  page does not need to change.

## Licensing

The audio in these videos is recorded with the macOS voice `Yuna`
(`say -v Yuna`). Apple's system voices are licensed for use on Apple devices
only, so this repo is **personal use**; do not redistribute the audio
commercially. Corpora built with edge-tts carry their own terms — see the
`KRChar` repository's README.

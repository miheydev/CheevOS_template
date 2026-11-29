---
name: youtube-transcript
description: "Gets a transcript of a YouTube video in two tiers: auto-captions for quick reconnaissance, local speech recognition (MacWhisper, whisper.cpp or another local tool) for a transcript you can quote. Optionally takes frames. Use when the user gives a YouTube link and wants the text of the video. Триггеры: «вытащи транскрипт с ютуба», «достань субтитры», «расшифруй видео», «что говорят в этом ролике». Критический разбор по транскрипту — скилл video-review."
---

# youtube-transcript

> Transcript from a YouTube video — two tiers, pick deliberately.

The user's request is a video URL (and, optionally, what they want from it). No URL — ask for one.

## The decision: which tier

**Default: auto-captions to find out what the video is, local speech recognition to actually analyse it.**

| | Auto-captions (`yt-dlp --write-auto-subs`) | Local recognition (`yt-dlp -f bestaudio` → local tool) |
|---|---|---|
| Cost | ~300 KB, seconds | ~30 MB audio, minutes (about 3.5 min for a 32-min video in one measurement) |
| Technical terms | mangled | recovered |
| Leaves the machine | no (YouTube already has it) | no (local model) |
| Use for | "what is this video about", timecode map, deciding whether it is worth a full review | the review itself — quotes, command names, anything that goes into notes |

**Do not download the video** unless frames are needed (`ffmpeg -ss <t> -frames:v 1` for a screen, a slide, a version number). Decide that **after** reconnaissance, not before. Measured on one 32-minute video: video 102 MB · audio 31 MB · captions 327 KB.

**Why this default — the measurement.** On one Russian-dubbed course video, the course's own technical terms were counted in both transcripts:

| Transcript | Terms found |
|---|---|
| YouTube auto-captions | **1** (`/MCP`) |
| Local Whisper model (turbo size) | **13** — `settings.json` ×3, `/compact` ×2, `/clear` ×2, `/mcp` ×2, `/init`, `/context`, `PreToolUse`, `Drizzle` |

YouTube's ASR turned `/clear` into «сшли», `/compact` into «сшкопаct», `PreToolUse` into «Prools», `settings.json` into «settings.jonjon». The speaker articulates fine — the local model hears them. This is one measurement on one Russian-language video, not a law; on clear English speech the gap is smaller. But for anything where exact names end up in notes, run local recognition.

## Tier 1 — reconnaissance

```bash
yt-dlp --skip-download --print "%(title)s|%(uploader)s|%(channel_follower_count)s|%(upload_date)s|%(duration_string)s|%(view_count)s|%(like_count)s" "<URL>"
yt-dlp --write-auto-subs --sub-langs "ru.*,en.*" --convert-subs srt --skip-download -o "<id>.%(ext)s" "<URL>"
python3 scripts/dedupe_srt.py <id>.ru.vtt 25 > transcript.md
```

`scripts/dedupe_srt.py` (next to this file) collapses YouTube's rolling captions (each cue repeats the tail of the previous one) into paragraphs with timecodes — the second argument is the paragraph length in seconds. It handles both `.vtt` and `.srt`.

**A gap in caption coverage is itself a finding.** The timing data exposes silent stretches; in one case a 46-second gap against 25 normal 4–7 s transitions was how an un-dubbed lesson got caught. Worth a look whenever something feels missing:

```bash
grep -oE "^[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}" <id>.ru.vtt | sort -u | awk -F'[:.]' '{t=$1*3600+$2*60+$3+$4/1000; if(prev!="" && t-prev>4) printf "ПРОБЕЛ %.0f с: %02d:%02d -> %02d:%02d\n", t-prev, prev/60, prev%60, t/60, t%60; prev=t}'
```

## Tier 2 — the analysis transcript

```bash
yt-dlp -f bestaudio -o "<id>-audio.%(ext)s" "<URL>"
ffmpeg -nostdin -hide_banner -loglevel error -i <id>-audio.webm -vn -ac 1 -ar 16000 -c:a pcm_s16le <id>.wav
# then run whichever local recognition tool is installed (MacWhisper CLI, whisper.cpp, ...)
# on <id>.wav with an explicit LOCAL model and the language set, writing SRT to transcript-local.srt
```

**Always pass the model explicitly, and make it a local one.** Without an explicit model, some tools (MacWhisper's CLI among them) use whatever is selected in their UI, which may be a **cloud** model — then the audio leaves the machine. Check the tool's own documentation for the exact flags. No local tool installed — say so and fall back to Tier 1 captions, flagging that technical terms in them are unreliable.

**If the tool seems to hang,** the queue is stuck, not the model: stop the stuck process and re-run. Speed sanity check — a short sample (about 90 s of audio) should finish in seconds, not minutes.

**Whisper hallucinates on silence** — runs of near-identical lines, `Продолжение следует…`, `Субтитры…`. Strip them when reflowing. Useful inversion: a run of repeats is evidence that the segment genuinely has no speech.

## Tier 3 — frames, only if needed

Download to a **temporary folder**, take the frames, **delete the video in the same turn**:

```bash
yt-dlp -f "bv*[height<=1080]+ba/b[height<=1080]" --merge-output-format mp4 -o "<temp>/<id>.mp4" "<URL>"
ffmpeg -nostdin -hide_banner -loglevel error -ss 00:16:35 -i "<temp>/<id>.mp4" -frames:v 1 -q:v 3 frame.jpg
rm -f "<temp>/<id>.mp4"
```

**Open-source video is never kept — not in the repo, and not in any recordings archive either.** The `url:` field in the review notes **is** the archive: one `yt-dlp` re-fetches it. The audio from Tier 2 goes the same way — delete it once the transcript is written to the notes folder.

**Why the rule:** a folder of publicly retrievable YouTube files accumulates gigabytes fast, and every one of them already has its source URL recorded in the notes. The user's own recordings are the opposite case: there is no source link to fall back on, so they are archived (outside the repo). Conference recordings and client material are **not** open sources — leave them alone.

**No colons in output filenames** — `ffmpeg` reads them as a protocol and fails with `Protocol not found`.

Frames earn their place when they carry something the transcript cannot: a version number in a model selector (dates the footage), an on-screen defect the author did not mention, what happens during a silent stretch. Frames themselves may be kept — they are small, and they are the reason the video was fetched. **Frames from someone else's video still don't go into the repo**: note the timecode in the notes so the frame can be re-taken, and redraw the idea for your own slides.

## Limitations

- Auto-captions exist only if YouTube generated them; local recognition always works but needs the audio.
- `yt-dlp` gets rate-limited (HTTP 429) on repeated subtitle pulls — space them out.
- Neither tier sees the screen. Anything shown and not spoken needs a frame.

## Related

- Skill `video-review` — critical review of someone else's recording from this transcript (criticality gate, fact-checking, frames, video deletion).
- Review notes convention (folder layout, mandatory sections) → described in skill `video-review`; notes live in `example-knowledge-base/Learning/`.

#!/usr/bin/env python3
"""Схлопывает бегущие автосубтитры YouTube (vtt/srt) в читаемые абзацы с таймкодами.

    python3 dedupe_srt.py <файл.vtt|файл.srt> [длина абзаца в секундах, по умолчанию 25]
"""
import re
import sys

TS = re.compile(r"(\d{2}):(\d{2}):(\d{2})[.,](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[.,](\d{3})")
TAG = re.compile(r"<[^>]+>")


def parse(path):
    cues = []
    start = None
    buf = []
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        m = TS.match(line.strip())
        if m:
            if start is not None and buf:
                cues.append((start, " ".join(buf).strip()))
            h, mi, s, ms = (int(x) for x in m.groups()[:4])
            start = h * 3600 + mi * 60 + s + ms / 1000
            buf = []
            continue
        line = TAG.sub("", line).strip()
        if not line or line.isdigit() or line.startswith(("WEBVTT", "Kind:", "Language:")):
            continue
        buf.append(line)
    if start is not None and buf:
        cues.append((start, " ".join(buf).strip()))
    return cues


def merge(prev, cur):
    """Возвращает хвост cur, которого ещё нет в prev (по самому длинному совпадению суффикс/префикс)."""
    if not prev:
        return cur
    if cur in prev:
        return ""
    limit = min(len(prev), len(cur))
    for n in range(limit, 0, -1):
        if prev[-n:] == cur[:n]:
            return cur[n:]
    return " " + cur


def hhmm(sec):
    return "%02d:%02d" % (int(sec) // 60, int(sec) % 60)


def main(path, chunk=25.0):
    cues = parse(path)
    text = ""
    out = []
    para_start = cues[0][0] if cues else 0.0
    para = ""
    for start, line in cues:
        add = merge(text, line)
        if not add:
            continue
        text += add
        para += add
        if start - para_start >= chunk:
            out.append("**[%s]** %s" % (hhmm(para_start), para.strip()))
            para = ""
            para_start = start
    if para.strip():
        out.append("**[%s]** %s" % (hhmm(para_start), para.strip()))
    print("\n\n".join(out))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 25.0)

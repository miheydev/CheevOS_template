#!/usr/bin/env python3
"""
Генерация картинок через OpenAI Images API (gpt-image-1.5 по умолчанию).

Usage:
    python3 gen_image.py "<prompt>" [--size 1024x1024] [--quality high] \
        [--model gpt-image-1.5] [--out <path>] [-n 1]

Ключ тянется из переменной окружения OPENAI_API_KEY или из файла .env
в корне рабочего пространства (запускай из корня). Ключ не выводится.
Результат — PNG файл(ы), путь печатается в stdout последней строкой.
"""
from __future__ import annotations

import argparse
import base64
import os
import sys
from datetime import datetime
from pathlib import Path

WORKSPACE = Path.cwd()
ENV_CANDIDATES = [
    WORKSPACE / ".env",
]
DEFAULT_OUT = WORKSPACE / "Docs" / "generated-images"


def load_api_key() -> str:
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key
    for env_file in ENV_CANDIDATES:
        if not env_file.exists():
            continue
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            if k.strip() == "OPENAI_API_KEY":
                return v.strip().strip('"').strip("'")
    sys.exit("error: OPENAI_API_KEY не найден ни в окружении, ни в .env в корне рабочего пространства")


def slugify(text: str, max_len: int = 40) -> str:
    cleaned = "".join(c if c.isalnum() or c in " -_" else " " for c in text.lower())
    tokens = cleaned.split()
    slug = "-".join(tokens)[:max_len].strip("-")
    return slug or "image"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("prompt", help="Текстовый промпт")
    p.add_argument("--model", default="gpt-image-1.5")
    p.add_argument("--size", default="1024x1024",
                   help="1024x1024 | 1536x1024 | 1024x1536 | auto")
    p.add_argument("--quality", default="high", choices=["low", "medium", "high", "auto"])
    p.add_argument("--out", default=None,
                   help="Путь к PNG или к папке. По умолчанию Docs/generated-images/ в рабочем пространстве")
    p.add_argument("-n", "--count", type=int, default=1)
    args = p.parse_args()

    api_key = load_api_key()

    try:
        from openai import OpenAI
    except ImportError:
        sys.exit("error: pip install openai (>=1.0)")

    client = OpenAI(api_key=api_key)

    print(f"-> model={args.model} size={args.size} quality={args.quality} n={args.count}",
          file=sys.stderr)

    resp = client.images.generate(
        model=args.model,
        prompt=args.prompt,
        size=args.size,
        quality=args.quality,
        n=args.count,
    )

    if args.out:
        out = Path(args.out).expanduser()
    else:
        out = DEFAULT_OUT

    if args.count > 1 or out.is_dir() or (not out.suffix and not out.exists()):
        out.mkdir(parents=True, exist_ok=True)
        base_dir = out
        base_name = None
    else:
        base_dir = out.parent
        base_dir.mkdir(parents=True, exist_ok=True)
        base_name = out.name

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    slug = slugify(args.prompt)

    saved: list[Path] = []
    for i, item in enumerate(resp.data):
        b64 = getattr(item, "b64_json", None)
        url = getattr(item, "url", None)
        if b64:
            data = base64.b64decode(b64)
        elif url:
            import urllib.request
            data = urllib.request.urlopen(url).read()
        else:
            sys.exit("error: в ответе нет ни b64_json, ни url")

        if base_name and args.count == 1:
            filename = base_name
        else:
            suffix = f"-{i+1}" if args.count > 1 else ""
            filename = f"{stamp}-{slug}{suffix}.png"
        path = base_dir / filename
        path.write_bytes(data)
        saved.append(path)
        print(f"  saved: {path}", file=sys.stderr)

    for path in saved:
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

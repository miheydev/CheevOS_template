#!/usr/bin/env python3
"""
Parse Safari .webarchive file and extract design tokens.

Usage:
    python3 parse-webarchive.py <path-to.webarchive> [--output-dir /tmp/ds-extract]

Outputs:
    <output-dir>/css/           — all CSS files
    <output-dir>/fonts/         — all font files (.woff2, .woff, .ttf)
    <output-dir>/index.html     — main HTML
    <output-dir>/css-analysis.json — extracted tokens from CSS analysis
"""

import argparse
import json
import os
import plistlib
import re
import sys
from collections import Counter
from pathlib import Path


def extract_resources(data, output_dir):
    """Extract CSS, fonts, HTML from webarchive plist data."""
    css_dir = os.path.join(output_dir, 'css')
    fonts_dir = os.path.join(output_dir, 'fonts')
    os.makedirs(css_dir, exist_ok=True)
    os.makedirs(fonts_dir, exist_ok=True)

    stats = {'css': [], 'fonts': [], 'images': 0, 'js': 0}

    for r in data.get('WebSubresources', []):
        mime = r.get('WebResourceMIMEType', '')
        url = r.get('WebResourceURL', '')
        raw = r.get('WebResourceData', b'')
        if not raw:
            continue

        fname = url.split('/')[-1].split('?')[0]

        # CSS
        if mime == 'text/css':
            # Avoid name collisions
            existing = os.path.join(css_dir, fname)
            if os.path.exists(existing):
                base, ext = os.path.splitext(fname)
                fname = f"{base}_{len(stats['css'])}{ext}"
            path = os.path.join(css_dir, fname)
            with open(path, 'wb') as f:
                f.write(raw)
            stats['css'].append({'name': fname, 'size': len(raw), 'url': url})

        # Fonts
        elif 'font' in mime.lower() or fname.endswith(('.woff2', '.woff', '.ttf', '.otf')):
            path = os.path.join(fonts_dir, fname)
            with open(path, 'wb') as f:
                f.write(raw)
            stats['fonts'].append({'name': fname, 'size': len(raw)})

        elif 'image' in mime:
            stats['images'] += 1
        elif 'javascript' in mime:
            stats['js'] += 1

    # Main HTML
    main = data.get('WebMainResource', {})
    html_data = main.get('WebResourceData', b'')
    if html_data:
        with open(os.path.join(output_dir, 'index.html'), 'wb') as f:
            f.write(html_data)

    return stats


def analyze_css(css_dir):
    """Analyze all CSS files and extract design tokens."""
    all_css = ''
    for fname in sorted(os.listdir(css_dir)):
        if fname.endswith('.css'):
            with open(os.path.join(css_dir, fname), 'r', errors='replace') as f:
                all_css += f.read() + '\n'

    result = {
        'total_css_chars': len(all_css),
        'font_faces': [],
        'colors_by_frequency': [],
        'font_families': [],
        'font_sizes': [],
        'border_radii': [],
        'box_shadows': [],
        'breakpoints': [],
        'css_variables': {},
    }

    # @font-face
    for ff in re.findall(r'@font-face\s*\{([^}]+)\}', all_css):
        family = re.search(r"font-family:\s*['\"]?([^'\";\n}]+)", ff)
        weight = re.search(r"font-weight:\s*(\d+|normal|bold)", ff)
        src = re.search(r"url\(['\"]?([^'\")\s]+)", ff)
        if family:
            result['font_faces'].append({
                'family': family.group(1).strip(),
                'weight': weight.group(1) if weight else '400',
                'src': src.group(1)[:80] if src else None,
            })

    # Colors (hex)
    hex_colors = re.findall(r'#(?:[0-9a-fA-F]{3,4}){1,2}\b', all_css)
    # Normalize to lowercase
    normalized = [c.lower() for c in hex_colors]
    for color, count in Counter(normalized).most_common(50):
        result['colors_by_frequency'].append({'color': color, 'count': count})

    # Font families
    families = re.findall(r'font-family:\s*([^;}{]+)', all_css)
    fam_counter = Counter(f.strip().split(',')[0].strip().strip("'\"") for f in families)
    for fam, count in fam_counter.most_common(10):
        result['font_families'].append({'family': fam, 'count': count})

    # Font sizes
    sizes = re.findall(r'font-size:\s*([\d.]+(?:px|rem|em|vw|vh|%))', all_css)
    for size, count in Counter(sizes).most_common(25):
        result['font_sizes'].append({'size': size, 'count': count})

    # Border radius
    radii = re.findall(r'border-radius:\s*([\d.]+(?:px|rem|em|%)\s*(?:[\d.]+(?:px|rem|em|%)\s*){0,3})', all_css)
    for r_val, count in Counter(r.strip() for r in radii).most_common(15):
        result['border_radii'].append({'value': r_val, 'count': count})

    # Box shadows (deduplicated, top 10)
    shadows = re.findall(r'box-shadow:\s*([^;}{]+)', all_css)
    for shadow, count in Counter(s.strip() for s in shadows).most_common(10):
        if shadow != 'none':
            result['box_shadows'].append({'value': shadow[:120], 'count': count})

    # Breakpoints
    bps = re.findall(r'@media[^{]*\(min-width:\s*([\d.]+(?:px|em|rem))\)', all_css)
    result['breakpoints'] = sorted(set(bps), key=lambda x: float(re.match(r'[\d.]+', x).group()))

    # CSS custom properties (non-WP, non-swiper)
    for var_name, var_val in re.findall(r'(--[\w-]+)\s*:\s*([^;}{]+)', all_css):
        val = var_val.strip()
        # Filter out noise: WP admin vars, pseudo-selectors as values
        if (not var_name.startswith('--wp-')
            and not var_name.startswith('--wp--')
            and not val.startswith(':')
            and not val.startswith('disabled')
            and not val.startswith('hover')
            and not val.startswith('focus')
            and not val.startswith('last-child')
            and not val.startswith('first-child')
            and not val.startswith('nth-child')
            and not val.startswith('not(')
            and len(val) < 200):
            result['css_variables'][var_name] = val

    return result


def main():
    parser = argparse.ArgumentParser(description='Parse .webarchive and extract design tokens')
    parser.add_argument('webarchive', help='Path to .webarchive file')
    parser.add_argument('--output-dir', default='/tmp/ds-extract', help='Output directory')
    args = parser.parse_args()

    if not os.path.exists(args.webarchive):
        print(f'ERROR: File not found: {args.webarchive}', file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)

    print(f'Parsing {args.webarchive}...')
    with open(args.webarchive, 'rb') as f:
        data = plistlib.load(f)

    # Extract resources
    stats = extract_resources(data, args.output_dir)

    print(f'\n--- Extracted ---')
    print(f'CSS files: {len(stats["css"])}')
    for css in stats['css']:
        print(f'  {css["name"]} ({css["size"]:,} bytes)')
    print(f'Fonts: {len(stats["fonts"])}')
    for font in stats['fonts']:
        print(f'  {font["name"]} ({font["size"]:,} bytes)')
    print(f'Images: {stats["images"]}')
    print(f'JS: {stats["js"]}')

    # Analyze CSS
    css_dir = os.path.join(args.output_dir, 'css')
    if os.listdir(css_dir):
        print(f'\nAnalyzing CSS...')
        analysis = analyze_css(css_dir)

        analysis_path = os.path.join(args.output_dir, 'css-analysis.json')
        with open(analysis_path, 'w') as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)

        print(f'\n--- CSS Analysis ---')
        print(f'Total CSS: {analysis["total_css_chars"]:,} chars')
        print(f'@font-face: {len(analysis["font_faces"])}')
        for ff in analysis['font_faces']:
            print(f'  {ff["family"]} (weight: {ff["weight"]})')
        print(f'Unique colors: {len(analysis["colors_by_frequency"])}')
        print(f'Top 5 colors:')
        for c in analysis['colors_by_frequency'][:5]:
            print(f'  {c["color"]}: {c["count"]}x')
        print(f'Font families: {len(analysis["font_families"])}')
        for fam in analysis['font_families'][:5]:
            print(f'  {fam["family"]}: {fam["count"]}x')
        print(f'CSS variables: {len(analysis["css_variables"])}')
        print(f'Breakpoints: {analysis["breakpoints"]}')
        print(f'\nSaved: {analysis_path}')
    else:
        print('No CSS files found.')

    print(f'\nOutput: {args.output_dir}/')


if __name__ == '__main__':
    main()

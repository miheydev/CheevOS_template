#!/usr/bin/env python3
"""
Design System Extractor — browser-based token extraction via Playwright.

Usage:
    python extract.py <url> [--output-dir /tmp/ds-extract] [--dark-mode]

Outputs:
    <output-dir>/tokens-light.json   — extracted tokens (light mode)
    <output-dir>/tokens-dark.json    — extracted tokens (dark mode, if --dark-mode)
    <output-dir>/screenshot-light.png
    <output-dir>/screenshot-dark.png  (if --dark-mode)
"""

import argparse
import json
import os
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description='Extract design tokens from a website')
    parser.add_argument('url', help='URL to extract from')
    parser.add_argument('--output-dir', default='/tmp/ds-extract', help='Output directory')
    parser.add_argument('--dark-mode', action='store_true', help='Also extract dark mode tokens')
    parser.add_argument('--viewport-width', type=int, default=1440, help='Viewport width')
    parser.add_argument('--viewport-height', type=int, default=900, help='Viewport height')
    parser.add_argument('--timeout', type=int, default=30000, help='Navigation timeout (ms)')
    args = parser.parse_args()

    # Ensure output dir exists
    os.makedirs(args.output_dir, exist_ok=True)

    # Load extraction script
    script_dir = Path(__file__).parent
    js_path = script_dir / 'extract-tokens.js'
    if not js_path.exists():
        print(f'ERROR: {js_path} not found', file=sys.stderr)
        sys.exit(1)
    js_code = js_path.read_text()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('ERROR: playwright not installed. Run: pip install playwright && playwright install chromium', file=sys.stderr)
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': args.viewport_width, 'height': args.viewport_height})

        print(f'Navigating to {args.url}...')
        try:
            page.goto(args.url, wait_until='networkidle', timeout=args.timeout)
        except Exception as e:
            print(f'WARNING: networkidle timeout, proceeding anyway: {e}', file=sys.stderr)
            try:
                page.goto(args.url, wait_until='domcontentloaded', timeout=args.timeout)
            except Exception as e2:
                print(f'ERROR: Could not load page: {e2}', file=sys.stderr)
                browser.close()
                sys.exit(1)

        # Light mode
        print('Taking screenshot (light)...')
        page.screenshot(path=os.path.join(args.output_dir, 'screenshot-light.png'), full_page=True)

        print('Extracting tokens (light)...')
        tokens_light = page.evaluate(js_code)
        light_path = os.path.join(args.output_dir, 'tokens-light.json')
        with open(light_path, 'w') as f:
            json.dump(tokens_light, f, indent=2, ensure_ascii=False)
        print(f'Saved: {light_path}')

        # Dark mode
        if args.dark_mode:
            print('Switching to dark mode...')
            page.emulate_media(color_scheme='dark')
            page.wait_for_timeout(1500)  # let transitions complete

            print('Taking screenshot (dark)...')
            page.screenshot(path=os.path.join(args.output_dir, 'screenshot-dark.png'), full_page=True)

            print('Extracting tokens (dark)...')
            tokens_dark = page.evaluate(js_code)
            dark_path = os.path.join(args.output_dir, 'tokens-dark.json')
            with open(dark_path, 'w') as f:
                json.dump(tokens_dark, f, indent=2, ensure_ascii=False)
            print(f'Saved: {dark_path}')

        browser.close()

    # Summary
    print('\n--- Extraction complete ---')
    n_colors = len(set(tokens_light.get('colors', {}).get('text', []) +
                       tokens_light.get('colors', {}).get('background', []) +
                       tokens_light.get('colors', {}).get('border', []) +
                       tokens_light.get('colors', {}).get('svg', [])))
    n_fonts = len(tokens_light.get('typography', {}).get('families', []))
    n_vars = len(tokens_light.get('cssVariables', {}))
    n_components = (len(tokens_light.get('components', {}).get('buttons', [])) +
                    len(tokens_light.get('components', {}).get('cards', [])) +
                    len(tokens_light.get('components', {}).get('inputs', [])))

    print(f'Colors: {n_colors} unique')
    print(f'Fonts: {n_fonts}')
    print(f'CSS variables: {n_vars}')
    print(f'Components: {n_components}')
    print(f'Output: {args.output_dir}/')


if __name__ == '__main__':
    main()

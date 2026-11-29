#!/usr/bin/env python3
"""Mechanical hygiene scan of Claude Code auto-memory (Phase 1 of the memory-audit skill).

Read-only. Lives in a file because some environments block heredocs.

Usage:
    python3 memory-audit-scan.py [MEMORY_DIR]

Without an argument the memory folder is computed from the current working
directory: ~/.claude/projects/<cwd with non-alphanumeric chars replaced by '-'>/memory
"""
import os, re, sys, time, glob
from collections import defaultdict

def default_memory_dir():
    slug = re.sub(r'[^A-Za-z0-9]', '-', os.getcwd())
    return os.path.join(os.path.expanduser('~'), '.claude', 'projects', slug, 'memory')

MEMORY = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default_memory_dir()
# Skills of the workspace (for wikilinks that point to a skill), resolved before chdir
SKILLS = os.path.join(os.getcwd(), '.agents', 'skills')
skill_names = {d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d))} if os.path.isdir(SKILLS) else set()

if not os.path.isdir(MEMORY) or not os.path.isfile(os.path.join(MEMORY, 'MEMORY.md')):
    print(f'Memory folder or MEMORY.md not found: {MEMORY}')
    print('Pass the memory folder explicitly as the first argument.')
    sys.exit(1)
os.chdir(MEMORY)

mem_files = sorted([f for f in glob.glob('*.md') if f != 'MEMORY.md'])
mem_set = set(mem_files)
memory_md = open('MEMORY.md').read()

def parse_fm(text):
    if not text.startswith('---'): return {}, text
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', text, re.DOTALL)
    if not m: return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            k, v = line.split(':', 1); fm[k.strip()] = v.strip()
    return fm, m.group(2)

entries = {}
for f in mem_files:
    text = open(f).read()
    fm, body = parse_fm(text)
    entries[f] = {'name': fm.get('name',''), 'type': fm.get('type',''),
                  'body': body, 'body_len': len(body.strip()),
                  'mtime': os.path.getmtime(f), 'text': text}

def resolve_wikilink(slug):
    """Smart match: try direct, with type prefix, dash/underscore variants, then skills."""
    variants = {slug, slug.replace('-','_'), slug.replace('_','-')}
    hits = []
    for v in variants:
        for ext in ['', 'feedback_', 'reference_', 'project_', 'user_']:
            if f'{ext}{v}.md' in mem_set: hits.append(('memory', f'{ext}{v}.md'))
        if v in skill_names: hits.append(('skill', v))
    # dedupe
    return list(dict.fromkeys(hits))

# 1. Orphans
orphans = [f for f in mem_files if f not in memory_md]
# 2. Index-only
referenced = set(re.findall(r'\(([a-z0-9_\-]+\.md)\)', memory_md))
index_only = sorted(referenced - mem_set - {'MEMORY.md'})
# 3. Wikilinks
broken_wl, ambig_wl = [], []
for f in mem_files:
    for slug in set(re.findall(r'\[\[([a-z0-9_\-]+)\]\]', entries[f]['text'])):
        hits = resolve_wikilink(slug)
        if not hits: broken_wl.append((f, slug))
        elif len(hits) > 1: ambig_wl.append((f, slug, hits))
# 4. Duplicate slugs
slug_map = defaultdict(list)
for f, e in entries.items():
    if e['name']: slug_map[e['name']].append(f)
dupes = {k: v for k, v in slug_map.items() if len(v) > 1}
# 5. Empty
empty = [(f, e['body_len']) for f, e in entries.items() if e['body_len'] < 50]
# 6. Missing frontmatter
no_fm = [f for f, e in entries.items() if not (e['name'] and e['type'])]
# 7. Stale projects (>60d + active words)
active = re.compile(r'\b(in progress|active|planning|активн|в процессе|планир)\b', re.I)
now = time.time()
stale = [(f, int((now - entries[f]['mtime'])/86400)) for f in entries
         if f.startswith('project_') and (now - entries[f]['mtime']) > 60*86400
         and active.search(entries[f]['body'])]
# 8. Invalid type
valid = {'user','feedback','project','reference'}
bad_type = [(f, e['type']) for f, e in entries.items() if e['type'] and e['type'] not in valid]

def section(title, items, fmt=lambda x: f'  • {x}'):
    print(f'--- {title} ({len(items)}) ---')
    for x in items: print(fmt(x))
    print()

print(f'\nMemory audit — {time.strftime("%Y-%m-%d")} — {len(mem_files)} files — {MEMORY}\n')
section('1. ORPHANS (on disk, not in MEMORY.md)', orphans)
section('2. INDEX-ONLY (in MEMORY.md, not on disk)', index_only)
section('3. BROKEN WIKILINKS (no target after smart match)', broken_wl,
        lambda x: f'  • {x[0]} → [[{x[1]}]]')
section('4. AMBIGUOUS WIKILINKS (>1 target)', ambig_wl,
        lambda x: f'  • {x[0]} → [[{x[1]}]] matches: {x[2]}')
section('5. DUPLICATE SLUGS (same frontmatter name:)', list(dupes.items()),
        lambda x: f'  • name="{x[0]}":\n      ' + '\n      '.join(f'- {f}' for f in x[1]))
section('6. EMPTY (body < 50 chars)', empty, lambda x: f'  • {x[0]} (body={x[1]} chars)')
section('7. MISSING FRONTMATTER (no name: or no type:)', no_fm)
section('8. STALE PROJECTS (>60d + active-state words)', stale,
        lambda x: f'  • {x[0]} (age={x[1]}d)')
section('9. INVALID TYPE TOKEN', bad_type, lambda x: f'  • {x[0]} (type={x[1]!r})')

total = sum(map(len, [orphans, index_only, broken_wl, ambig_wl, dupes, empty, no_fm, stale, bad_type]))
print(f'=== TOTAL FINDINGS: {total} ===')

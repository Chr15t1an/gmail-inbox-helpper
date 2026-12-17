#!/usr/bin/env python3
"""Inbox roll-up ping: read new lines of skill/decisions/YYYY-MM.md since the last run and send one
ntfy message listing what needs Christian (NEEDS_ATTENTION, JOB_APP_FOLLOWUP) and what was filed for
his information (DIGEST). Independent of whichever tool runs the sweep.

  python3 scripts/rollup.py [--dry-run]

State: data/rollup-state.json holds {"<file>": <lines already reported>}. Never prints the ntfy topic.
"""
import json, re, sys, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEC = ROOT / 'skill' / 'decisions'
STATE = ROOT / 'data' / 'rollup-state.json'
NEED = {'NEEDS_ATTENTION', 'JOB_APP_FOLLOWUP'}
MAX_LINES = 15


def topic():
    for line in (Path.home() / '.ai-toolkit' / '.env').read_text().splitlines():
        if line.startswith('NTFY_TOPIC='):
            return line.split('=', 1)[1].strip().strip('"\'')
    sys.exit('NTFY_TOPIC not found in ~/.ai-toolkit/.env')


def sender_name(s):
    s = s.strip()
    m = re.match(r'"?([^"<]+?)"?\s*<', s)
    return (m.group(1) if m else s).strip()[:30]


def main():
    dry = '--dry-run' in sys.argv
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    files = sorted(DEC.glob('20??-??.md'))[-2:]  # this month and last, for month turnover
    need, digest, new_state = [], [], dict(state)
    for f in files:
        lines = f.read_text().splitlines()
        start = state.get(f.name)
        if start is None:  # first run: only today's lines, never a months-old backlog
            today = f'- {date.today().isoformat()} |'
            start = next((i for i, l in enumerate(lines) if l.startswith(today)), len(lines))
        for l in lines[start:]:
            p = [x.strip() for x in l.lstrip('- ').split('|')]
            if len(p) < 6:
                continue
            acct, cat, frm, subj = p[1], p[2], p[4], p[5]
            item = f'{acct} · {sender_name(frm)} — {subj[:60]}'
            if cat in NEED:
                need.append((acct, item))
            elif cat == 'DIGEST':
                digest.append(item)
        new_state[f.name] = len(lines)
    if not need and not digest:
        print('rollup: nothing new')
    else:
        counts = {}
        for a, _ in need:
            counts[a] = counts.get(a, 0) + 1
        body = [f"{len(need)} need you: " + (', '.join(f'{a} {n}' for a, n in counts.items()) or 'none')]
        body += [i for _, i in need][:MAX_LINES]
        if digest:
            body.append('Filed for your info:')
            body += digest[:MAX_LINES]
            if len(digest) > MAX_LINES:
                body.append(f'+{len(digest) - MAX_LINES} more')
        msg = '\n'.join(body)
        if dry:
            print(msg)
        else:
            req = urllib.request.Request(f'https://ntfy.sh/{topic()}', data=msg.encode(),
                                         headers={'Title': 'Inbox roll-up', 'User-Agent': 'curl/8'})
            urllib.request.urlopen(req, timeout=20).read()
            print(f'rollup: sent ({len(need)} need you, {len(digest)} filed)')
    if not dry:
        STATE.parent.mkdir(exist_ok=True)
        STATE.write_text(json.dumps(new_state))


if __name__ == '__main__':
    main()

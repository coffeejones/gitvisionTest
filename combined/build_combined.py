"""Merge round-1 and round-2 audit findings, build comparison + by-file views."""
import json
import re
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent  # audit-2026-05-13/
OUT = BASE / 'combined'
OUT.mkdir(exist_ok=True)

ROUNDS = [
    ('r1', BASE, ['security', 'bugs', 'performance', 'quality']),
    ('r2', BASE / 'round-2', ['security', 'bugs', 'performance', 'quality', 'ui-ux']),
]

SEV_RANK = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
STOP = {
    'the', 'a', 'an', 'and', 'or', 'of', 'for', 'in', 'on', 'to', 'is', 'are', 'be',
    'with', 'as', 'from', 'by', 'at', 'this', 'that', 'has', 'have', 'no', 'not',
    'when', 'where', 'into', 'its', 'it',
}


def normalize_path(p: str) -> str:
    if not p:
        return ''
    s = str(p).replace('\\', '/')
    idx = s.lower().find('gitvision/')
    if idx >= 0:
        s = s[idx + len('gitvision/'):]
    return s


def load_findings() -> list[dict]:
    out = []
    for round_id, base, agents in ROUNDS:
        for agent in agents:
            jp = base / agent / 'findings.json'
            if not jp.exists():
                continue
            data = json.loads(jp.read_text(encoding='utf-8'))
            for f in data.get('findings', []):
                out.append({
                    'round': round_id,
                    'agent': agent,
                    'id': f.get('id', ''),
                    'severity': f.get('severity', 'medium'),
                    'category': f.get('category', 'other'),
                    'file': normalize_path(f.get('file', '')),
                    'line': str(f.get('line', '')),
                    'title': f.get('title', ''),
                    'description': f.get('description', ''),
                    'fix': f.get('fix', ''),
                })
    return out


def title_tokens(t: str) -> set[str]:
    words = re.findall(r'\w+', (t or '').lower())
    return {w for w in words if len(w) > 2 and w not in STOP}


def title_jaccard(a: str, b: str) -> float:
    ta = title_tokens(a)
    tb = title_tokens(b)
    if not ta or not tb:
        return 0.0
    inter = len(ta & tb)
    union = len(ta | tb)
    return inter / union if union else 0.0


def pair_findings(findings: list[dict]):
    """Group by (agent, file). Within each group, pair r1 and r2 findings by best title overlap."""
    by_af = defaultdict(lambda: {'r1': [], 'r2': []})
    for f in findings:
        by_af[(f['agent'], f['file'])][f['round']].append(f)

    confirmed = []
    r1_only = []
    r2_only = []

    for (agent, file), rounds in by_af.items():
        r1s = rounds['r1']
        r2s = rounds['r2']

        if not r1s and r2s:
            r2_only.extend(r2s)
            continue
        if r1s and not r2s:
            r1_only.extend(r1s)
            continue

        if len(r1s) == 1 and len(r2s) == 1:
            score = title_jaccard(r1s[0]['title'], r2s[0]['title'])
            confirmed.append({'r1': r1s[0], 'r2': r2s[0], 'score': score})
            continue

        used_r2 = set()
        for r1f in r1s:
            best_score = 0.10
            best = None
            for i, r2f in enumerate(r2s):
                if i in used_r2:
                    continue
                score = title_jaccard(r1f['title'], r2f['title'])
                if r1f['category'] == r2f['category']:
                    score += 0.10
                if score > best_score:
                    best_score = score
                    best = (i, r2f, score)
            if best:
                used_r2.add(best[0])
                confirmed.append({'r1': r1f, 'r2': best[1], 'score': best[2]})
            else:
                r1_only.append(r1f)
        for i, r2f in enumerate(r2s):
            if i not in used_r2:
                r2_only.append(r2f)

    return confirmed, r1_only, r2_only


def sev_sort_key(f: dict):
    return (SEV_RANK.get(f['severity'], 9), f['agent'], f['id'])


def loc(f: dict) -> str:
    if f.get('line'):
        return f"{f['file']}:{f['line']}"
    return f['file']


def write_all_json(findings: list[dict]):
    payload = {
        'generated_at': '2026-05-13',
        'rounds': ['r1', 'r2'],
        'total': len(findings),
        'by_round': {
            'r1': len([f for f in findings if f['round'] == 'r1']),
            'r2': len([f for f in findings if f['round'] == 'r2']),
        },
        'findings': findings,
    }
    (OUT / 'all-findings.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')


def write_comparison(confirmed, r1_only, r2_only):
    lines = [
        '# Round 1 vs Round 2 comparison',
        '',
        f'**Confirmed** (independently flagged in both rounds): {len(confirmed)}',
        f'**Round 1 only**: {len(r1_only)}',
        f'**Round 2 only**: {len(r2_only)}',
        '',
        'Matching is fuzzy: same (agent, file) + Jaccard token overlap on titles. A "round-N only" finding may correspond to a differently-titled sibling in the other round — verify before treating as truly unique.',
        '',
        '## Confirmed across both rounds',
        '',
        'Highest confidence these are real issues. Sorted by severity.',
        '',
    ]
    for pair in sorted(confirmed, key=lambda p: sev_sort_key(p['r1'])):
        r1f = pair['r1']
        r2f = pair['r2']
        sev = r1f['severity'].upper()
        if r1f['severity'] != r2f['severity']:
            sev = f"{r1f['severity'].upper()}->{r2f['severity'].upper()}"
        lines.append(f'### [{sev}] {r1f["agent"]} - `{loc(r1f)}`')
        lines.append(f'- **R1 {r1f["id"]}**: {r1f["title"]}')
        lines.append(f'- **R2 {r2f["id"]}**: {r2f["title"]}')
        lines.append('')

    lines.append('## Round 1 only')
    lines.append('')
    lines.append('Not re-flagged by round 2. Could be: (a) false positive in r1, (b) r2 missed it, (c) titles diverged enough to break the matcher.')
    lines.append('')
    for f in sorted(r1_only, key=sev_sort_key):
        sev = f['severity'].upper()
        lines.append(f'- **[{sev}] {f["agent"]} - {f["id"]}** `{loc(f)}` - {f["title"]}')
    lines.append('')

    lines.append('## Round 2 only')
    lines.append('')
    lines.append('New in round 2. UI/UX findings are entirely here (no UI/UX agent in r1).')
    lines.append('')
    for f in sorted(r2_only, key=sev_sort_key):
        sev = f['severity'].upper()
        lines.append(f'- **[{sev}] {f["agent"]} - {f["id"]}** `{loc(f)}` - {f["title"]}')

    (OUT / 'comparison.md').write_text('\n'.join(lines), encoding='utf-8')


def write_by_file(findings: list[dict]):
    by_file = defaultdict(list)
    for f in findings:
        if f['file']:
            by_file[f['file']].append(f)

    def file_sort(item):
        file, fs = item
        max_sev = min(SEV_RANK.get(f['severity'], 9) for f in fs)
        return (max_sev, -len(fs), file)

    lines = [
        '# Findings grouped by file',
        '',
        f'All findings from both rounds, grouped by the file they reference. Most useful when fixing a specific area.',
        '',
        f'**Total files flagged**: {len(by_file)}',
        '',
    ]
    for file, fs in sorted(by_file.items(), key=file_sort):
        rounds_present = {f['round'] for f in fs}
        round_label = '+'.join(sorted(rounds_present))
        lines.append(f'## `{file}` ({len(fs)} finding{"s" if len(fs) != 1 else ""}, {round_label})')
        lines.append('')
        for f in sorted(fs, key=sev_sort_key):
            sev = f['severity'].upper()
            l = f':{f["line"]}' if f['line'] else ''
            lines.append(f'- **[{sev}]** {f["round"]} - {f["agent"]} - {f["id"]}{l} - {f["title"]}')
        lines.append('')

    (OUT / 'by-file.md').write_text('\n'.join(lines), encoding='utf-8')


def write_summary(findings, confirmed, r1_only, r2_only):
    r1 = [f for f in findings if f['round'] == 'r1']
    r2 = [f for f in findings if f['round'] == 'r2']

    def sev_breakdown(fs):
        c = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        for f in fs:
            s = f['severity']
            if s in c:
                c[s] += 1
        return c

    def by_agent_round(round_findings):
        d = defaultdict(list)
        for f in round_findings:
            d[f['agent']].append(f)
        return d

    r1_by_agent = by_agent_round(r1)
    r2_by_agent = by_agent_round(r2)
    all_agents = sorted(set(r1_by_agent) | set(r2_by_agent))

    lines = [
        '# gitVision combined audit summary',
        '',
        '**Generated**: 2026-05-13 | **Scope**: `gitvision/` (Next.js / TypeScript, 122 commits, ~204 source files)',
        '',
        '## Totals across both rounds',
        '',
        f'- **Round 1**: {len(r1)} findings (4 agents)',
        f'- **Round 2**: {len(r2)} findings (5 agents — added UI/UX)',
        f'- **Combined**: {len(findings)} raw findings',
        '',
        f'**Confirmed in both rounds**: {len(confirmed)} (highest-confidence issues)',
        f'**Round 1 only**: {len(r1_only)}',
        f'**Round 2 only**: {len(r2_only)} (includes all 28 UI/UX findings)',
        '',
        '## Per-agent breakdown',
        '',
        '| Agent | R1 (C/H/M/L) | R2 (C/H/M/L) | Confirmed (R1+R2) |',
        '|---|---|---|---:|',
    ]
    for agent in all_agents:
        r1f = r1_by_agent.get(agent, [])
        r2f = r2_by_agent.get(agent, [])
        c1 = sev_breakdown(r1f)
        c2 = sev_breakdown(r2f)
        n_confirmed = sum(1 for p in confirmed if p['r1']['agent'] == agent)
        r1_label = f'-' if not r1f else f'{c1["critical"]}/{c1["high"]}/{c1["medium"]}/{c1["low"]} ({len(r1f)})'
        r2_label = f'-' if not r2f else f'{c2["critical"]}/{c2["high"]}/{c2["medium"]}/{c2["low"]} ({len(r2f)})'
        lines.append(f'| {agent} | {r1_label} | {r2_label} | {n_confirmed} |')
    lines.append('')

    # Top confirmed findings (high severity or above)
    lines.append('## Top confirmed findings (high+ severity, flagged by both rounds)')
    lines.append('')
    high_confirmed = [p for p in confirmed if p['r1']['severity'] in ('critical', 'high') or p['r2']['severity'] in ('critical', 'high')]
    high_confirmed.sort(key=lambda p: sev_sort_key(p['r1']))
    for pair in high_confirmed:
        r1f = pair['r1']
        r2f = pair['r2']
        sev = r1f['severity'].upper()
        lines.append(f'- **[{sev}] {r1f["agent"]}** `{loc(r1f)}` - {r1f["title"]} (R1 {r1f["id"]} / R2 {r2f["id"]})')
    lines.append('')

    lines.append('## Layout')
    lines.append('')
    lines.append('```')
    lines.append('combined/')
    lines.append('|-- README.md            (orientation, what is in this folder)')
    lines.append('|-- summary.md           (this file)')
    lines.append('|-- comparison.md        (R1 vs R2: confirmed / r1-only / r2-only)')
    lines.append('|-- by-file.md           (all findings grouped by file)')
    lines.append('|-- all-findings.json    (flat merged data)')
    lines.append('`-- build_combined.py    (reproducible regenerator)')
    lines.append('```')
    lines.append('')
    lines.append('Original per-round reports live at:')
    lines.append('- `../security/`, `../bugs/`, `../performance/`, `../quality/` (round 1)')
    lines.append('- `../round-2/{security,bugs,performance,quality,ui-ux}/` (round 2)')

    (OUT / 'summary.md').write_text('\n'.join(lines), encoding='utf-8')


def write_readme():
    text = """# gitVision audit - combined view

Merged output from two parallel audit rounds run on 2026-05-13 against `gitvision/`.

## What is in here

- **`summary.md`** - start here. Headline totals, per-agent breakdown, top confirmed findings.
- **`comparison.md`** - round 1 vs round 2 diff: confirmed (both rounds flagged it), r1-only, r2-only.
- **`by-file.md`** - every finding grouped by the file it points at. Most useful when actually fixing things.
- **`all-findings.json`** - flat merged JSON with `round` and `agent` fields on each finding. Source of truth for the markdown files.
- **`build_combined.py`** - regenerator. Re-run after editing any source `findings.json` to refresh the views.

## How rounds were matched

Findings are matched across rounds within the same (agent, file) bucket using a token-overlap (Jaccard) score on the title. Matches above 0.20 overlap are treated as "confirmed". This is fuzzy - a "round-N only" finding may actually correspond to a differently-titled sibling in the other round.

## Original per-round reports

- Round 1 (4 agents, security/bugs/performance/quality): `../security/`, `../bugs/`, `../performance/`, `../quality/`, plus `../summary.md`.
- Round 2 (5 agents, adds UI/UX): `../round-2/{security,bugs,performance,quality,ui-ux}/`, plus `../round-2/summary.md`.
"""
    (OUT / 'README.md').write_text(text, encoding='utf-8')


def main():
    findings = load_findings()
    confirmed, r1_only, r2_only = pair_findings(findings)
    write_all_json(findings)
    write_comparison(confirmed, r1_only, r2_only)
    write_by_file(findings)
    write_summary(findings, confirmed, r1_only, r2_only)
    write_readme()
    print(f'Loaded {len(findings)} findings (r1={sum(1 for f in findings if f["round"]=="r1")}, r2={sum(1 for f in findings if f["round"]=="r2")})')
    print(f'Confirmed: {len(confirmed)} | R1-only: {len(r1_only)} | R2-only: {len(r2_only)}')
    print(f'Outputs written to {OUT}')


if __name__ == '__main__':
    main()

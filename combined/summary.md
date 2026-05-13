# gitVision combined audit summary

**Generated**: 2026-05-13 | **Scope**: `gitvision/` (Next.js / TypeScript, 122 commits, ~204 source files)

## Totals across both rounds

- **Round 1**: 97 findings (4 agents)
- **Round 2**: 127 findings (5 agents — added UI/UX)
- **Combined**: 224 raw findings

**Confirmed in both rounds**: 38 (highest-confidence issues)
**Round 1 only**: 59
**Round 2 only**: 89 (includes all 28 UI/UX findings)

> **Note on overlap**: 38/224 = 17% confirmed seems low at first glance, but it reflects that two independent audit passes on the same code find largely *complementary* findings, not identical ones. The agents are non-deterministic and prioritise different angles. **Treat confirmed findings as the high-confidence subset; treat the rest as additional surface area worth checking individually.**

## File hotspots (most-flagged across all rounds + agents)

These files attracted findings from many angles and rounds — fixing them yields compounding wins. Full per-file detail is in [by-file.md](by-file.md).

| File | Findings | Worst severity | Why it matters |
|---|---:|---|---|
| [`lib/github.ts`](by-file.md) | 17 | CRITICAL | The hot path of the entire app. Sequential commit fetches, 250-line orchestrator, scoped-npm bug, info-disclosure, parseRepoUrl issues. |
| [`lib/graph.ts`](by-file.md) | 15 | CRITICAL | Go/C#/Python import resolvers all do O(n²) scans; sequential reads; tarball OOM + missing extraction caps. |
| [`components/views/Constellation.tsx`](by-file.md) | 11 | HIGH | 1138 lines, mouse-only canvas (a11y), d3 full-bundle import, re-render storm during slider scrub. |
| [`lib/storage.ts`](by-file.md) | 11 | HIGH | Non-atomic writes, sequential reads, inconsistent with `jobs.ts` durability — flagged by all 4 agent dimensions. |
| [`components/views/CodePanel.tsx`](by-file.md) | 7 | HIGH | 1768-line god-component, repeated compute on every render. |
| `lib/rateLimit.ts` | 5+ | HIGH | `X-Forwarded-For` bypass + ineffective cleanup. |
| `app/api/sessions/[id]/*.ts` | 5+ | HIGH | Whole session-ownership cluster: spoofable, leaked, no ownership check on AI routes. |
| `app/api/debug/code-analysis/route.ts` | 4+ | HIGH | Unauthenticated full-pipeline endpoint mounted in production. |

## Top 5 fixes ranked by impact / effort

These are all confirmed by **both rounds** unless noted:

1. **Gate `/api/debug/code-analysis` on `NODE_ENV`** — 1 line; closes a DoS vector. (R1 SEC-001 / R2 SEC-004)
2. **Fix `fetchNpmMeta` scoped-package encoding** (BUG-006 r2 only) — 1 line; dep-health currently silently broken for every modern repo. *R2-only finding; verify before merging.*
3. **Fix `continue fileLoop` bug in secrets scanner** (BUG-003 r2 only) — 1 line; precise patterns currently dead-code on dense files. *R2-only finding; verify before merging.*
4. **`mapWithConcurrency` for commit fetches** (PERF-001 both rounds) — helper exists, 5-10x speedup on the hot path.
5. **HMAC-signed owner tokens + strip ownerId from GETs + filter `/api/sessions`** — closes the entire IDOR cluster (SEC-001/002/003/004 + QUAL-001).

## Per-agent breakdown

| Agent | R1 (C/H/M/L) | R2 (C/H/M/L) | Confirmed (R1+R2) |
|---|---|---|---:|
| bugs | 0/6/11/8 (25) | 0/6/11/4 (21) | 5 |
| performance | 0/9/13/3 (25) | 3/10/11/2 (26) | 11 |
| quality | 0/5/15/5 (25) | 0/5/11/14 (30) | 10 |
| security | 0/5/12/5 (22) | 0/5/12/5 (22) | 12 |
| ui-ux | - | 0/8/15/5 (28) | 0 |

## Top confirmed findings (high+ severity, flagged by both rounds)

- **[HIGH] bugs** `lib/depsHealth/index.ts:46` - fetchRepoTree ref='HEAD' silently sends literal 'HEAD' to GitHub Trees API (R1 BUG-006 / R2 BUG-019)
- **[HIGH] performance** `lib/github.ts:179` - fetchCommitFileChanges runs sequential GitHub API calls (N+1 await-in-loop) (R1 PERF-001 / R2 PERF-001)
- **[HIGH] performance** `lib/graph.ts:1006` - parseGo does O(specs * keys) scan over byPath for every Go file (R1 PERF-002 / R2 PERF-002)
- **[HIGH] performance** `lib/storage.ts:62` - listSessions reads every session file sequentially (R1 PERF-003 / R2 PERF-006)
- **[HIGH] performance** `lib/codeAnalysis/blastRadius.ts:343` - BFS uses Array.shift() — quadratic on large blast radii (R1 PERF-004 / R2 PERF-004)
- **[HIGH] performance** `lib/graph.ts:754` - parseCSharp falls back to full ix.csharpFqnToPath linear scan per inheritance match (R1 PERF-008 / R2 PERF-012)
- **[HIGH] quality** `mcp/__tests__/server.test.ts:9` - MCP tool handlers have no functional test coverage (R1 QUAL-001 / R2 QUAL-013)
- **[HIGH] quality** `lib/storage.ts:11` - Two file-based stores use inconsistent durability + env patterns (R1 QUAL-005 / R2 QUAL-020)
- **[HIGH] security** `app/api/debug/code-analysis/route.ts:44` - Unauthenticated debug endpoint accepts arbitrary repo URLs and runs full extract+parse pipeline (R1 SEC-001 / R2 SEC-004)
- **[HIGH] security** `app/api/sessions/[id]/route.ts:22` - Ownership check is a plain-text header comparison against a localStorage UUID (R1 SEC-002 / R2 SEC-001)
- **[HIGH] security** `app/api/sessions/[id]/route.ts:35` - GET /api/sessions/[id] returns full session including ownerId to any caller (R1 SEC-003 / R2 SEC-003)
- **[HIGH] security** `lib/rateLimit.ts:51` - Client IP is trusted unconditionally from X-Forwarded-For (rate-limit bypass) (R1 SEC-005 / R2 SEC-009)
- **[MEDIUM] performance** `components/views/DependencyCanvas.tsx:250` - byLayer.values() spread + Math.max for widest layer on every layout (R1 PERF-021 / R2 PERF-009)
- **[MEDIUM] quality** `lib/github.ts:404` - analyzeRepo function spans 250 lines with deeply nested error paths (R1 QUAL-014 / R2 QUAL-005)
- **[LOW] performance** `lib/graph.ts:950` - Python import fallback does full byPath.keys() scan (R1 PERF-025 / R2 PERF-013)

## Layout

```
combined/
|-- README.md            (orientation, what is in this folder)
|-- summary.md           (this file)
|-- comparison.md        (R1 vs R2: confirmed / r1-only / r2-only)
|-- by-file.md           (all findings grouped by file)
|-- all-findings.json    (flat merged data)
`-- build_combined.py    (reproducible regenerator)
```

Original per-round reports live at:
- `../security/`, `../bugs/`, `../performance/`, `../quality/` (round 1)
- `../round-2/{security,bugs,performance,quality,ui-ux}/` (round 2)
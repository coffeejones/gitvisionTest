# Findings grouped by file

All findings from both rounds, grouped by the file they reference. Most useful when fixing a specific area.

**Total files flagged**: 71

## `lib/github.ts` (17 findings, r1+r2)

- **[CRITICAL]** r2 - performance - PERF-001:172-192 - fetchCommitFileChanges runs N awaits serially (N+1 antipattern)
- **[HIGH]** r1 - performance - PERF-001:179 - fetchCommitFileChanges runs sequential GitHub API calls (N+1 await-in-loop)
- **[HIGH]** r2 - quality - QUAL-005:404-653 - analyzeRepo() is a 250-line orchestrator function
- **[HIGH]** r2 - security - SEC-005:535 - Server logs full error messages and stack traces from analyzeRepo to stderr
- **[MEDIUM]** r1 - bugs - BUG-016:52 - parseRepoUrl accepts arbitrary path segments as 'owner/repo'
- **[MEDIUM]** r1 - performance - PERF-016:411 - downloadTarballArchive buffers entire repo tarball in memory
- **[MEDIUM]** r2 - performance - PERF-017:513-575 - Tarball is downloaded, written to disk, then re-read for extraction (extra disk write)
- **[MEDIUM]** r1 - performance - PERF-022:451 - Sort over full commits array allocates a copy just for earliest/latest dates
- **[MEDIUM]** r1 - quality - QUAL-008:187 - fetchCommitFileChanges silently swallows per-commit failures
- **[MEDIUM]** r2 - quality - QUAL-010:187-191 - fetchCommitFileChanges swallows per-commit errors without context
- **[MEDIUM]** r1 - quality - QUAL-014:404 - analyzeRepo function spans 250 lines with deeply nested error paths
- **[MEDIUM]** r2 - quality - QUAL-016:39-42 - Two separate Octokit clients with hardcoded user agent string
- **[MEDIUM]** r2 - security - SEC-006:52 - parseRepoUrl accepts owner/repo with scheme prefixes (e.g. javascript:foo/bar) — stored verbatim
- **[LOW]** r1 - bugs - BUG-020:187 - Per-commit fetch failures swallowed with no diagnostics
- **[LOW]** r2 - performance - PERF-025:255-263 - computeCoChange has O(filesInCommit^2) pair generation without an upper file-count check before sort
- **[LOW]** r2 - quality - QUAL-017:506 - CODE_ANALYSIS_TIMEOUT_MS hardcoded inside analyzeRepo
- **[LOW]** r2 - quality - QUAL-026:478 - Magic '120' for hotspot cap with rationale only in comment

## `lib/graph.ts` (15 findings, r1+r2)

- **[CRITICAL]** r2 - performance - PERF-002:1001-1022 - Go import resolver scans entire byPath Map for every spec (O(specs*files))
- **[CRITICAL]** r2 - performance - PERF-003:324-347 - readCodeFiles awaits fs.stat + fs.readFile sequentially for every file
- **[HIGH]** r2 - bugs - BUG-001:235 - Tarball downloaded entirely into a Buffer — OOM on multi-GB repos
- **[HIGH]** r2 - bugs - BUG-002:247 - Tar extraction has no decompressed-size cap — disk-exhaustion vector
- **[HIGH]** r1 - performance - PERF-002:1006 - parseGo does O(specs * keys) scan over byPath for every Go file
- **[HIGH]** r1 - performance - PERF-008:754 - parseCSharp falls back to full ix.csharpFqnToPath linear scan per inheritance match
- **[HIGH]** r2 - performance - PERF-012:752-760 - C# resolver does linear scan over entire csharpFqnToPath map per inheritance
- **[HIGH]** r2 - performance - PERF-013:950-953 - Python resolver fuzzy-matches by scanning all byPath keys
- **[HIGH]** r1 - quality - QUAL-003:30 - SKIP_DIRS list (17 entries) duplicated across three walkers
- **[MEDIUM]** r1 - bugs - BUG-009:1043 - computeLayers recursion stack-overflows on deep dep chains
- **[MEDIUM]** r1 - quality - QUAL-006:1279 - Unused imports kept alive with 'void' suppressions
- **[MEDIUM]** r1 - quality - QUAL-012:12 - Regex-based parser pipeline marked deprecated yet still actively used
- **[MEDIUM]** r1 - quality - QUAL-018:187 - GitHub API failures absorbed silently in three places, each different
- **[LOW]** r1 - performance - PERF-025:950 - Python import fallback does full byPath.keys() scan
- **[LOW]** r1 - security - SEC-020:247 - tar.x runs without strict mode / explicit overwrite controls

## `components/views/Constellation.tsx` (11 findings, r1+r2)

- **[HIGH]** r1 - performance - PERF-006:471 - allCoChange recreated as new array reference on every render
- **[HIGH]** r1 - performance - PERF-009:21 - Full d3 bundle imported with `import * as d3 from 'd3'`
- **[HIGH]** r2 - ui-ux - UX-002:202 - Constellation FileNode is a clickable div without role or keyboard handler
- **[MEDIUM]** r2 - bugs - BUG-013:610 - Autoplay useEffect re-creates setTimeout on every timeIndex change — stale timer can leak under rapid pause/play
- **[MEDIUM]** r2 - bugs - BUG-017:836 - maxChurn defaults to 1 when scrubber filters all hotspots — slider becomes a 1..1 dead control
- **[MEDIUM]** r1 - performance - PERF-012:729 - authorTintFor recreated each render, used inside rfNodes useMemo
- **[MEDIUM]** r1 - performance - PERF-013:833 - selectedHotspot computed with Array.find on every render (no memo)
- **[MEDIUM]** r1 - quality - QUAL-011:30 - EXT_COLORS/EXT_STYLE file-extension palettes duplicated
- **[MEDIUM]** r1 - quality - QUAL-015:1 - 1138-line view component with layout algorithm + filter UI + time-scrubber inline
- **[LOW]** r1 - performance - PERF-024:416 - packByFolder re-sorts each folder's files on every layout call
- **[LOW]** r1 - quality - QUAL-023:453 - ConstellationInner manages 10 useState hooks

## `lib/storage.ts` (11 findings, r1+r2)

- **[HIGH]** r1 - bugs - BUG-001:95 - Non-atomic session writes corrupt on concurrent refresh
- **[HIGH]** r1 - performance - PERF-003:62 - listSessions reads every session file sequentially
- **[HIGH]** r2 - performance - PERF-006:57-87 - listSessions reads every session JSON file serially on landing page GET
- **[HIGH]** r1 - quality - QUAL-005:11 - Two file-based stores use inconsistent durability + env patterns
- **[MEDIUM]** r1 - performance - PERF-015:43 - Snapshots written via blocking writeFile, no chunking, on the request path
- **[MEDIUM]** r2 - performance - PERF-022:23-127 - Sessions hold the entire snapshot history in memory and write the whole file per append
- **[MEDIUM]** r2 - quality - QUAL-009:78-80 - Corrupted session files silently skipped in listSessions
- **[LOW]** r1 - bugs - BUG-022:67 - listSessions silently drops corrupted session files
- **[LOW]** r2 - quality - QUAL-020:43 - storage.ts writes session files non-atomically while jobs.ts/feedback.ts use temp+rename
- **[LOW]** r1 - quality - QUAL-025:11 - Captured-at-import DATA_DIR breaks process-env-late tests
- **[LOW]** r1 - security - SEC-018:19 - Session id collisions are possible at scale — nanoid(10) gives only 10 chars

## `components/views/CodePanel.tsx` (7 findings, r1+r2)

- **[HIGH]** r2 - quality - QUAL-003:1-1768 - CodePanel.tsx is 1,768 lines containing the entire Code tab
- **[HIGH]** r1 - quality - QUAL-004:1 - 1768-line component file with deeply nested view logic
- **[MEDIUM]** r1 - bugs - BUG-013:248 - useEffect missing dependency on cg.fileComplexity
- **[MEDIUM]** r1 - performance - PERF-019:263 - computeTestCoverage + findDuplicateGroups recomputed on every cg ref change
- **[MEDIUM]** r2 - ui-ux - UX-009:1230 - Expand/collapse toggle buttons have no aria-expanded
- **[LOW]** r2 - quality - QUAL-021:186-248 - Mount-only useEffect with searchParams dependency that ignores subsequent changes
- **[LOW]** r2 - ui-ux - UX-026:1126 - Mixed spacing scale across HeavyFilesList, TopFunctionsList, and BlastSection

## `app/api/sessions/[id]/route.ts` (6 findings, r1+r2)

- **[HIGH]** r2 - security - SEC-001:22 - Ownership header is trivially spoofable — IDOR on rename/delete/refresh
- **[HIGH]** r1 - security - SEC-002:22 - Ownership check is a plain-text header comparison against a localStorage UUID
- **[HIGH]** r2 - security - SEC-002:23 - Legacy sessions without ownerId are open to anyone for delete/rename
- **[HIGH]** r1 - security - SEC-003:35 - GET /api/sessions/[id] returns full session including ownerId to any caller
- **[HIGH]** r2 - security - SEC-003:38 - GET on session is unauthenticated — any session id grants full read access
- **[MEDIUM]** r2 - security - SEC-008:42 - Stored secretFindings (file:line + preview) returned via unauthenticated GET

## `components/views/DependencyCanvas.tsx` (6 findings, r1+r2)

- **[HIGH]** r2 - performance - PERF-009:357-383 - DependencyCanvas creates a fresh data object for every node every selection change — defeats FileNode memo
- **[HIGH]** r2 - performance - PERF-010:133-137 - FileNode onClick is an inline arrow — memo can't prevent re-renders
- **[HIGH]** r2 - ui-ux - UX-001:133 - FileNode is a clickable div without role or keyboard handler
- **[MEDIUM]** r1 - performance - PERF-021:250 - byLayer.values() spread + Math.max for widest layer on every layout
- **[MEDIUM]** r2 - ui-ux - UX-014:1 - React Flow canvases lack mobile pinch-zoom hints and touch sizing
- **[LOW]** r2 - performance - PERF-026:326-345 - visibleEdges and positions recompute when graph.edges identity changes even if content is the same

## `lib/jobs.ts` (6 findings, r1+r2)

- **[HIGH]** r1 - bugs - BUG-005:128 - processJob check-then-act race on status
- **[HIGH]** r2 - performance - PERF-005:225-257 - recoverOrphanedJobs reads every job file sequentially on every fresh request
- **[MEDIUM]** r2 - quality - QUAL-007:54-65 - atomicWriteJson reimplemented identically in jobs.ts and feedback.ts
- **[MEDIUM]** r1 - quality - QUAL-010:144 - Mixed error-handling: silent skip on parse failures, console-only on processJob errors
- **[LOW]** r2 - quality - QUAL-018:264-290 - Test-only helpers exported as part of the public module surface
- **[LOW]** r1 - security - SEC-022:151 - Job error field carries raw exception messages from analyze pipeline

## `lib/rateLimit.ts` (6 findings, r1+r2)

- **[HIGH]** r1 - security - SEC-005:51 - Client IP is trusted unconditionally from X-Forwarded-For (rate-limit bypass)
- **[MEDIUM]** r1 - bugs - BUG-007:97 - cleanupExpired iterates first 6 keys, not 5 random ones
- **[MEDIUM]** r1 - quality - QUAL-017:97 - cleanupExpired only sweeps 5 buckets per call — useless under load
- **[MEDIUM]** r2 - security - SEC-009:51 - Rate limiter trusts client-supplied X-Forwarded-For with no proxy allowlist
- **[LOW]** r1 - performance - PERF-023:97 - Rate-limit cleanup samples only 5 keys; buckets Map can grow under attack
- **[LOW]** r2 - quality - QUAL-028:97-105 - Rate-limit cleanup samples only 5 keys, never converges on dense Maps

## `lib/signals.ts` (6 findings, r1+r2)

- **[HIGH]** r2 - performance - PERF-008:220-262 - hasTestCoverage walks all fileGraph.edges per hotspot (O(hotspots*edges))
- **[HIGH]** r1 - quality - QUAL-002:89 - METADATA_BASENAMES/METADATA_PATTERNS/isMetadataFile duplicated verbatim
- **[MEDIUM]** r2 - bugs - BUG-009:530 - detectActivityRecency: NaN days from malformed `latestIso` not guarded
- **[MEDIUM]** r1 - bugs - BUG-014:265 - median() silently returns 0 for empty array, biasing PR signals
- **[MEDIUM]** r1 - quality - QUAL-007:18 - Unused type imports (OutdatedDep, VulnerableDep, DeprecatedDep)
- **[MEDIUM]** r2 - quality - QUAL-008:26-32 - getDependencyHealths defined twice with same body

## `lib/codeAnalysis/blastRadius.ts` (5 findings, r1+r2)

- **[HIGH]** r1 - performance - PERF-004:343 - BFS uses Array.shift() — quadratic on large blast radii
- **[HIGH]** r2 - performance - PERF-004:342-359 - BFS uses Array.shift() — O(n^2) instead of O(n)
- **[MEDIUM]** r1 - bugs - BUG-017:365 - BFS hop initialization skews entryCount accounting at the cap
- **[MEDIUM]** r1 - quality - QUAL-019:318 - BfsEntry.filePath holds a function id, not a file path
- **[LOW]** r2 - quality - QUAL-023:216-223 - BfsEntry property `filePath` actually carries an encoded function id

## `app/api/debug/code-analysis/route.ts` (4 findings, r1+r2)

- **[HIGH]** r1 - bugs - BUG-002:44 - Debug endpoint accepts any GitHub URL with no rate limit or auth
- **[HIGH]** r1 - security - SEC-001:44 - Unauthenticated debug endpoint accepts arbitrary repo URLs and runs full extract+parse pipeline
- **[HIGH]** r2 - security - SEC-004:44 - Debug endpoint exposed in production with no auth and no rate limit
- **[LOW]** r2 - quality - QUAL-029:1-15 - Debug endpoint mounted on production routes with no auth gate

## `app/api/sessions/[id]/summary/route.ts` (4 findings, r1+r2)

- **[HIGH]** r2 - quality - QUAL-001:62-91 - AI summary endpoint mutates session without ownership check
- **[HIGH]** r2 - quality - QUAL-004:17-92 - AI route boilerplate duplicated between summary and health endpoints
- **[MEDIUM]** r2 - quality - QUAL-012:1 - Zero tests for AI summary/health API routes
- **[MEDIUM]** r1 - security - SEC-013:17 - AI summary endpoint has no ownership check — anyone can spend the budget on any session

## `components/RepoInputForm.tsx` (4 findings, r1+r2)

- **[HIGH]** r2 - ui-ux - UX-007:208 - Repo URL input uses type="text" and lacks inline validation
- **[MEDIUM]** r1 - bugs - BUG-012:164 - pollJob continues after component unmount
- **[MEDIUM]** r2 - ui-ux - UX-016:312 - Loading progress is faked but not announced to assistive tech
- **[LOW]** r2 - ui-ux - UX-027:229 - Submit button label uses ellipsis-arrow mix and en-dash placeholder

## `components/SessionToolbar.tsx` (4 findings, r2)

- **[HIGH]** r2 - bugs - BUG-004:128 - Refresh pollJob runs indefinitely after navigation/unmount (second occurrence of round-1 BUG-012 pattern)
- **[HIGH]** r2 - ui-ux - UX-006:139 - Destructive delete uses native window.confirm()
- **[MEDIUM]** r2 - ui-ux - UX-019:139 - Delete confirm doesn't mention snapshots will be lost
- **[LOW]** r2 - ui-ux - UX-028:215 - Share menu and overflow menu lack ARIA disclosure + keyboard arrow navigation

## `lib/depsHealth/index.ts` (4 findings, r1+r2)

- **[HIGH]** r1 - bugs - BUG-006:46 - fetchRepoTree ref='HEAD' silently sends literal 'HEAD' to GitHub Trees API
- **[MEDIUM]** r2 - performance - PERF-023:50-65 - Plugins run sequentially even though they're independent
- **[MEDIUM]** r2 - performance - PERF-024:98-141 - Manifest content fetched via GET /contents one-by-one rather than from already-extracted tarball
- **[LOW]** r2 - bugs - BUG-019:186 - ageMonths uses 30-day blocks — 'stale' fires at ~345 actual days, not 365

## `lib/gitLog.ts` (4 findings, r1+r2)

- **[HIGH]** r1 - bugs - BUG-003:226 - Temp git-clone directory cleanup is fire-and-forget
- **[MEDIUM]** r1 - security - SEC-007:112 - Owner/repo interpolated into clone URL with permissive validation
- **[MEDIUM]** r2 - security - SEC-007:112 - git clone URL built from user-supplied owner/repo — no character allowlist
- **[LOW]** r2 - quality - QUAL-024:130-135 - Generic git-clone failure surfaces 200 chars of stderr to UI

## `components/CommandPalette.tsx` (3 findings, r1+r2)

- **[HIGH]** r2 - ui-ux - UX-003:212 - Command palette modal lacks dialog semantics and focus trap
- **[MEDIUM]** r2 - performance - PERF-015:131-156 - Command palette filters allItems on every keystroke without indexing
- **[LOW]** r1 - bugs - BUG-023:79 - useMemo on snapshot can include functions list ordered by reference

## `components/views/PRFlow.tsx` (3 findings, r2)

- **[HIGH]** r2 - bugs - BUG-005:95 - Invalid PR createdAt yields NaN duration → 'NaNm' display + sort instability
- **[HIGH]** r2 - performance - PERF-011:178-190 - PRFlow runs d3-sankey layout on every render (outside useMemo)
- **[LOW]** r2 - bugs - BUG-018:132 - median picks index Math.floor(len/2) — wrong on even-length arrays, drifts from lib/signals.ts:265

## `app/api/sessions/route.ts` (2 findings, r1+r2)

- **[HIGH]** r1 - security - SEC-004:29 - GET /api/sessions exposes every session on the instance (no filter, no auth)
- **[MEDIUM]** r2 - quality - QUAL-011:37-55 - Rate-limit boilerplate duplicated across 4+ API routes

## `app/session/[id]/page.tsx` (2 findings, r2)

- **[HIGH]** r2 - performance - PERF-007:123-154 - Overview page recomputes findDuplicateGroups and computeTestCoverage twice per render
- **[MEDIUM]** r2 - security - SEC-014:197 - session.repoUrl rendered as href without scheme validation

## `components/ShareCardModal.tsx` (2 findings, r2)

- **[HIGH]** r2 - ui-ux - UX-005:77 - Share card and Contributor Wrapped modals lack dialog ARIA + use literal ✕ glyph button
- **[MEDIUM]** r2 - ui-ux - UX-017:82 - ShareCardModal uses dark+light Tailwind palette, others use TOK theme tokens

## `lib/depsHealth/ecosystems/npm.ts` (2 findings, r1+r2)

- **[HIGH]** r2 - bugs - BUG-006:31 - fetchNpmMeta encodes scoped packages as `%40scope%2Fname` — every scoped dep silently fails
- **[MEDIUM]** r1 - performance - PERF-014:31 - Full npm registry JSON fetched per package (megabytes for popular deps)

## `lib/security/secretsScan.ts` (2 findings, r1+r2)

- **[HIGH]** r2 - bugs - BUG-003:72 - Secret scanner's `continue fileLoop` skips remaining patterns on the same file — dead-code for late patterns on dense files
- **[HIGH]** r1 - performance - PERF-005:266 - walkRepoForSecrets reads files sequentially during repo extraction

## `mcp/__tests__/server.test.ts` (2 findings, r1+r2)

- **[HIGH]** r1 - quality - QUAL-001:9 - MCP tool handlers have no functional test coverage
- **[MEDIUM]** r2 - quality - QUAL-013:1 - MCP tool error paths are tested but happy paths are not

## `components/AdaptiveHome.tsx` (1 finding, r2)

- **[HIGH]** r2 - ui-ux - UX-008:86 - Hydration switch can flash MarketingHome before WorkspaceHome

## `components/FeedbackModal.tsx` (1 finding, r2)

- **[HIGH]** r2 - ui-ux - UX-004:136 - Feedback modal lacks dialog semantics and focus management

## `components/views/FileDetailsPanel.tsx` (1 finding, r1)

- **[HIGH]** r1 - performance - PERF-007:32 - commitsForFile uses Array.includes inside filter — O(commits * hotspotCommits)

## `lib/codeAnalysis/runtime.ts` (1 finding, r1)

- **[HIGH]** r1 - bugs - BUG-004:35 - ensureRuntime caches rejected promise forever

## `mcp/tools/analyzeRepo.ts` (1 finding, r2)

- **[HIGH]** r2 - quality - QUAL-002:131-152 - Identical jsonResult/errorResult helpers copy-pasted into all 7 MCP tools

## `lib/codeAnalysis/parse.ts` (7 findings, r1+r2)

- **[MEDIUM]** r1 - bugs - BUG-008:96 - tree-sitter Parser/Tree leak on synchronous throw after parse
- **[MEDIUM]** r2 - bugs - BUG-008:82 - Parser/tree never freed in try-finally — WASM heap leak on synchronous throw after parser.parse()
- **[MEDIUM]** r1 - performance - PERF-010:123 - Per-function decisionPoints.matches runs over body subtree N+1 times
- **[MEDIUM]** r1 - performance - PERF-011:31 - compiledQueryCache grows unbounded across server lifetime
- **[MEDIUM]** r2 - performance - PERF-016:31-52 - compiledQueryCache grows unboundedly across parse runs
- **[MEDIUM]** r1 - performance - PERF-018:182 - findEnclosingFunction is O(calls * functions) for call attribution
- **[MEDIUM]** r2 - performance - PERF-019:143-156 - findEnclosingFunction is O(calls * functions) per file

## `lib/feedback.ts` (7 findings, r1+r2)

- **[MEDIUM]** r1 - security - SEC-011:124 - Feedback description forwarded to webhook with no markdown escaping
- **[MEDIUM]** r2 - security - SEC-011:107 - Feedback entries persist caller IP alongside email and message — PII at rest
- **[MEDIUM]** r2 - security - SEC-012:124 - Feedback webhook URL not validated — SSRF / data-exfiltration vector if env is misset
- **[MEDIUM]** r2 - security - SEC-013:124 - Webhook POST uses no timeout and no abort signal
- **[MEDIUM]** r1 - security - SEC-014:105 - Feedback entries persist client-supplied pageUrl and userAgent verbatim
- **[MEDIUM]** r1 - security - SEC-016:124 - Outbound webhook fetch has no timeout — can stall request thread on a hung consumer
- **[LOW]** r1 - bugs - BUG-024:81 - clampContext '|| undefined' coerces 0-length email to undefined silently

## `lib/codeAnalysis/analyze.ts` (5 findings, r1+r2)

- **[MEDIUM]** r2 - quality - QUAL-006:18-37 - SKIP_DIRS set duplicated across analyze.ts, graph.ts, secretsScan.ts
- **[MEDIUM]** r1 - quality - QUAL-013:39 - MAX_FILE_BYTES / file-cap constants duplicated across walkers
- **[MEDIUM]** r1 - security - SEC-008:213 - Walker follows symlinks during repo analysis with no protection
- **[LOW]** r1 - bugs - BUG-019:187 - walkAndRead can exceed maxFiles by one entry
- **[LOW]** r2 - bugs - BUG-021:110 - prepareForRepo failures logged but swallowed — per-plugin index missing without skip reason

## `components/SessionShell.tsx` (4 findings, r2)

- **[MEDIUM]** r2 - ui-ux - UX-011:194 - Sidebar 'Search…' button is keyboard reachable but only labelled by title attr
- **[MEDIUM]** r2 - ui-ux - UX-013:167 - Sidebar is fixed-width 224px with no mobile fallback
- **[MEDIUM]** r2 - ui-ux - UX-021:78 - Keyboard shortcuts not documented in-app outside palette footer
- **[LOW]** r2 - ui-ux - UX-024:261 - Missing main landmark / skip-nav link

## `mcp/cache.ts` (4 findings, r1+r2)

- **[MEDIUM]** r2 - bugs - BUG-010:174 - setCached awaits the disk write — every MCP analyze_repo response blocked by ~MB-write I/O
- **[MEDIUM]** r1 - performance - PERF-017:67 - MCP cache: FIFO eviction at 8 entries forces evict-on-second-repo
- **[LOW]** r2 - quality - QUAL-030:25-26 - MCP cache imports AnalysisSnapshot type via relative path from app source tree
- **[LOW]** r2 - security - SEC-018:50 - SHA-1 used to derive cache key from repoUrl

## `components/views/HotspotTreemap.tsx` (3 findings, r2)

- **[MEDIUM]** r2 - performance - PERF-021:7 - Star-import of d3 pulls the entire library into the client bundle
- **[MEDIUM]** r2 - ui-ux - UX-010:123 - Treemap SVG is unlabeled for assistive tech
- **[MEDIUM]** r2 - ui-ux - UX-018:96 - Hotspot color scale uses 'less diverse → more diverse' but legend doesn't explain interpretation

## `lib/codeAnalysis/codeGraph.ts` (3 findings, r1+r2)

- **[MEDIUM]** r2 - performance - PERF-018:157-225 - Class-name disambiguation runs two extra passes over rawClasses
- **[MEDIUM]** r1 - performance - PERF-020:206 - Class method matching walks all functions per class
- **[LOW]** r1 - bugs - BUG-021:248 - basenameNoExt drops dot-prefix files inconsistently

## `lib/healthAnalysis.ts` (3 findings, r1+r2)

- **[MEDIUM]** r1 - quality - QUAL-009:86 - JSON parse fallback stuffs error text into 'needsWork' narrative
- **[LOW]** r1 - bugs - BUG-025:86 - Non-JSON model output dumps raw text into needsWork field
- **[LOW]** r2 - quality - QUAL-019:86-93 - Health-analysis JSON parse failure surfaces model output verbatim to user

## `lib/ownerId.ts` (3 findings, r1+r2)

- **[MEDIUM]** r1 - security - SEC-006:64 - Math.random fallback for owner-id when crypto.randomUUID is unavailable
- **[MEDIUM]** r2 - security - SEC-015:64 - Math.random() fallback used to generate UUID owner-ids when crypto.randomUUID missing
- **[MEDIUM]** r2 - security - SEC-016:33 - gv_owner_id cookie set without HttpOnly / Secure flags

## `app/api/sessions/[id]/health/route.ts` (2 findings, r1+r2)

- **[MEDIUM]** r1 - security - SEC-010:85 - Error responses surface raw exception messages from internal services
- **[MEDIUM]** r2 - security - SEC-010:84 - Upstream Anthropic API error messages are echoed to clients

## `components/MarketingHome.tsx` (2 findings, r2)

- **[MEDIUM]** r2 - ui-ux - UX-015:32 - Marketing hero/footer use fixed px-8 horizontal padding
- **[LOW]** r2 - security - SEC-022:146 - External links use rel="noopener" but not rel="noopener noreferrer"

## `components/views/HealthSummary.tsx` (2 findings, r2)

- **[MEDIUM]** r2 - ui-ux - UX-012:273 - Status detail text relies on line-clamp + title-only fallback
- **[LOW]** r2 - ui-ux - UX-025:130 - Eyebrow labels mix Title Case and sentence case

## `lib/aiBudget.ts` (2 findings, r1)

- **[MEDIUM]** r1 - security - SEC-012:28 - Daily AI budget kill-switch is process-local and resets on every deploy
- **[LOW]** r1 - bugs - BUG-018:32 - nextUtcMidnight returns yesterday's midnight in extreme DST/leap edge

## `lib/codeAnalysis/plugins/javascript.ts` (2 findings, r1+r2)

- **[MEDIUM]** r2 - quality - QUAL-014:383-1173 - parseJsDirect is a single 800-line walker function
- **[MEDIUM]** r1 - quality - QUAL-016:1 - Per-language plugins range 28k-42k bytes with parallel structure but ad-hoc helpers

## `lib/depsHealth/pool.ts` (2 findings, r1+r2)

- **[MEDIUM]** r1 - bugs - BUG-015:4 - mapWithConcurrency hangs on concurrency <= 0 and silently fails worker errors
- **[MEDIUM]** r2 - bugs - BUG-016:19 - mapWithConcurrency with concurrency=0 silently returns array of undefined holes (round-1 BUG-015 still present)

## `lib/feedbackTypes.ts` (2 findings, r1+r2)

- **[MEDIUM]** r2 - bugs - BUG-015:72 - Email regex `/^.+@.+\..+$/` accepts injection-laden inputs that downstream webhook treats as Discord/Slack markdown
- **[LOW]** r1 - security - SEC-021:72 - Email validation regex too permissive (allows control chars + multiple @ before TLD)

## `package.json` (2 findings, r1+r2)

- **[MEDIUM]** r1 - security - SEC-015:32 - lucide-react pinned to a pre-1.0 / unmaintained version range
- **[MEDIUM]** r2 - security - SEC-017:33 - lucide-react pinned to ^1.9.0 — version range unusually low for a 2026 release

## `app/api/jobs/[id]/route.ts` (1 finding, r1)

- **[MEDIUM]** r1 - security - SEC-009:14 - GET /api/jobs/[id] returns the full Job record (including ownerId) without ownership check

## `components/ContributorWrappedModal.tsx` (1 finding, r2)

- **[MEDIUM]** r2 - bugs - BUG-014:514 - download(): rapid clicks across cards race — finally always sets downloading=null even when another download started

## `components/LandingPanel.tsx` (1 finding, r2)

- **[MEDIUM]** r2 - ui-ux - UX-023:122 - First-visit hint uses animate-pulse with no prefers-reduced-motion override

## `components/SessionNameEditor.tsx` (1 finding, r2)

- **[MEDIUM]** r2 - ui-ux - UX-022:22 - Session rename has no loading or error feedback

## `components/views/ArchitecturePanel.tsx` (1 finding, r1)

- **[MEDIUM]** r1 - bugs - BUG-011:184 - Clipboard write rejection is swallowed but not caught

## `components/views/BlastRadiusPanel.tsx` (1 finding, r2)

- **[MEDIUM]** r2 - ui-ux - UX-020:40 - Domain term 'blast radius' appears unexplained on first contact

## `components/views/ClassCanvas.tsx` (1 finding, r2)

- **[MEDIUM]** r2 - performance - PERF-020:175-185 - ClassCanvas re-runs Dagre layout on every filter change without throttling

## `components/views/CommitActivity.tsx` (1 finding, r1)

- **[MEDIUM]** r1 - bugs - BUG-010:26 - Division by zero when all commit counts are zero

## `lib/codeAnalysis/astHash.ts` (1 finding, r2)

- **[MEDIUM]** r2 - performance - PERF-014:38-45 - FNV-1a hashing uses BigInt — significantly slower than 32-bit math

## `lib/codeAnalysis/blastRanking.ts` (1 finding, r2)

- **[MEDIUM]** r2 - bugs - BUG-012:167 - fromContainerType always undefined in encodeFn — recursive self-calls double-count as direct callers

## `lib/codeAnalysis/duplicates.ts` (1 finding, r2)

- **[MEDIUM]** r2 - bugs - BUG-011:62 - Duplicate detection silently skips bodyHash-less functions — false 'no duplicates' for regex-fallback languages

## `lib/codeAnalysis/plugins/csharp.ts` (1 finding, r2)

- **[MEDIUM]** r2 - quality - QUAL-015:1-905 - FQN-resolution plumbing duplicated across Java, C#, PHP plugins

## `lib/depsHealth/tree.ts` (1 finding, r2)

- **[MEDIUM]** r2 - bugs - BUG-007:39 - fetchRepoTree ignores `data.truncated` flag — silent partial dep-health analysis

## `lib/intelligence/classCanvas.ts` (1 finding, r1)

- **[MEDIUM]** r1 - quality - QUAL-020:94 - DEFAULT_MAX_CLASSES = 250 duplicated between classCanvas + classDiagram

## `lib/security/patterns.ts` (1 finding, r1)

- **[MEDIUM]** r1 - security - SEC-017:102 - JWT pattern regex has unbounded segment lengths (mild ReDoS risk)

## `app/api/feedback/route.ts` (2 findings, r1+r2)

- **[LOW]** r1 - quality - QUAL-024:86 - console.error here is correct; the eslint-disable comment is the smell
- **[LOW]** r2 - quality - QUAL-025:29-44 - Feedback rate-limit error shape differs from every other route

## `app/layout.tsx` (2 findings, r1+r2)

- **[LOW]** r1 - security - SEC-019:79 - Plausible analytics script loaded without Subresource Integrity
- **[LOW]** r2 - security - SEC-019:79 - Third-party Plausible script loaded with no SRI

## `components/views/PackagesPanel.tsx` (1 finding, r2)

- **[LOW]** r2 - security - SEC-021:41 - Unknown ecosystem falls through to google.com search URL — open-redirect-adjacent

## `eval/.env.example` (1 finding, r2)

- **[LOW]** r2 - security - SEC-020:2 - .env.example contains realistic-shaped placeholder API keys

## `lib/codeAnalysis/plugins/java.ts` (1 finding, r2)

- **[LOW]** r2 - quality - QUAL-027:115-125 - Tree-sitter QUERIES object kept 'for reference + tests' but referenced only by self-comment

## `lib/intelligence/healthSummary.ts` (1 finding, r1)

- **[LOW]** r1 - quality - QUAL-022:4 - Stale comment claims 21 deterministic signals; signals.ts has 17

## `lib/intelligence/structuralDiff.ts` (1 finding, r2)

- **[LOW]** r2 - bugs - BUG-020:142 - fnKey uses \x1F (US) but other modules use \x1E (RS) — inconsistent separators across codebase

## `mcp/buildServer.ts` (1 finding, r2)

- **[LOW]** r2 - quality - QUAL-022:41 - Server version pinned in source; drifts from package.json

## `mcp/server.ts` (1 finding, r1)

- **[LOW]** r1 - quality - QUAL-021:20 - Stale server.ts comment says 'Five tools' but seven are registered

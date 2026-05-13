# Round 1 vs Round 2 comparison

**Confirmed** (independently flagged in both rounds): 38
**Round 1 only**: 59
**Round 2 only**: 89

Matching is fuzzy: same (agent, file) + Jaccard token overlap on titles. A "round-N only" finding may correspond to a differently-titled sibling in the other round — verify before treating as truly unique.

## Confirmed across both rounds

Highest confidence these are real issues. Sorted by severity.

### [HIGH->LOW] bugs - `lib/depsHealth/index.ts:46`
- **R1 BUG-006**: fetchRepoTree ref='HEAD' silently sends literal 'HEAD' to GitHub Trees API
- **R2 BUG-019**: ageMonths uses 30-day blocks — 'stale' fires at ~345 actual days, not 365

### [HIGH->CRITICAL] performance - `lib/github.ts:179`
- **R1 PERF-001**: fetchCommitFileChanges runs sequential GitHub API calls (N+1 await-in-loop)
- **R2 PERF-001**: fetchCommitFileChanges runs N awaits serially (N+1 antipattern)

### [HIGH->CRITICAL] performance - `lib/graph.ts:1006`
- **R1 PERF-002**: parseGo does O(specs * keys) scan over byPath for every Go file
- **R2 PERF-002**: Go import resolver scans entire byPath Map for every spec (O(specs*files))

### [HIGH] performance - `lib/storage.ts:62`
- **R1 PERF-003**: listSessions reads every session file sequentially
- **R2 PERF-006**: listSessions reads every session JSON file serially on landing page GET

### [HIGH] performance - `lib/codeAnalysis/blastRadius.ts:343`
- **R1 PERF-004**: BFS uses Array.shift() — quadratic on large blast radii
- **R2 PERF-004**: BFS uses Array.shift() — O(n^2) instead of O(n)

### [HIGH] performance - `lib/graph.ts:754`
- **R1 PERF-008**: parseCSharp falls back to full ix.csharpFqnToPath linear scan per inheritance match
- **R2 PERF-012**: C# resolver does linear scan over entire csharpFqnToPath map per inheritance

### [HIGH->MEDIUM] quality - `mcp/__tests__/server.test.ts:9`
- **R1 QUAL-001**: MCP tool handlers have no functional test coverage
- **R2 QUAL-013**: MCP tool error paths are tested but happy paths are not

### [HIGH->LOW] quality - `lib/storage.ts:11`
- **R1 QUAL-005**: Two file-based stores use inconsistent durability + env patterns
- **R2 QUAL-020**: storage.ts writes session files non-atomically while jobs.ts/feedback.ts use temp+rename

### [HIGH] security - `app/api/debug/code-analysis/route.ts:44`
- **R1 SEC-001**: Unauthenticated debug endpoint accepts arbitrary repo URLs and runs full extract+parse pipeline
- **R2 SEC-004**: Debug endpoint exposed in production with no auth and no rate limit

### [HIGH] security - `app/api/sessions/[id]/route.ts:22`
- **R1 SEC-002**: Ownership check is a plain-text header comparison against a localStorage UUID
- **R2 SEC-001**: Ownership header is trivially spoofable — IDOR on rename/delete/refresh

### [HIGH] security - `app/api/sessions/[id]/route.ts:35`
- **R1 SEC-003**: GET /api/sessions/[id] returns full session including ownerId to any caller
- **R2 SEC-003**: GET on session is unauthenticated — any session id grants full read access

### [HIGH->MEDIUM] security - `lib/rateLimit.ts:51`
- **R1 SEC-005**: Client IP is trusted unconditionally from X-Forwarded-For (rate-limit bypass)
- **R2 SEC-009**: Rate limiter trusts client-supplied X-Forwarded-For with no proxy allowlist

### [MEDIUM] bugs - `lib/codeAnalysis/parse.ts:96`
- **R1 BUG-008**: tree-sitter Parser/Tree leak on synchronous throw after parse
- **R2 BUG-008**: Parser/tree never freed in try-finally — WASM heap leak on synchronous throw after parser.parse()

### [MEDIUM] bugs - `lib/signals.ts:265`
- **R1 BUG-014**: median() silently returns 0 for empty array, biasing PR signals
- **R2 BUG-009**: detectActivityRecency: NaN days from malformed `latestIso` not guarded

### [MEDIUM] bugs - `lib/depsHealth/pool.ts:4`
- **R1 BUG-015**: mapWithConcurrency hangs on concurrency <= 0 and silently fails worker errors
- **R2 BUG-016**: mapWithConcurrency with concurrency=0 silently returns array of undefined holes (round-1 BUG-015 still present)

### [MEDIUM] performance - `lib/codeAnalysis/parse.ts:123`
- **R1 PERF-010**: Per-function decisionPoints.matches runs over body subtree N+1 times
- **R2 PERF-019**: findEnclosingFunction is O(calls * functions) per file

### [MEDIUM] performance - `lib/codeAnalysis/parse.ts:31`
- **R1 PERF-011**: compiledQueryCache grows unbounded across server lifetime
- **R2 PERF-016**: compiledQueryCache grows unboundedly across parse runs

### [MEDIUM] performance - `lib/codeAnalysis/codeGraph.ts:206`
- **R1 PERF-020**: Class method matching walks all functions per class
- **R2 PERF-018**: Class-name disambiguation runs two extra passes over rawClasses

### [MEDIUM->HIGH] performance - `components/views/DependencyCanvas.tsx:250`
- **R1 PERF-021**: byLayer.values() spread + Math.max for widest layer on every layout
- **R2 PERF-009**: DependencyCanvas creates a fresh data object for every node every selection change — defeats FileNode memo

### [MEDIUM->LOW] performance - `lib/github.ts:451`
- **R1 PERF-022**: Sort over full commits array allocates a copy just for earliest/latest dates
- **R2 PERF-025**: computeCoChange has O(filesInCommit^2) pair generation without an upper file-count check before sort

### [MEDIUM] quality - `lib/github.ts:187`
- **R1 QUAL-008**: fetchCommitFileChanges silently swallows per-commit failures
- **R2 QUAL-010**: fetchCommitFileChanges swallows per-commit errors without context

### [MEDIUM->LOW] quality - `lib/healthAnalysis.ts:86`
- **R1 QUAL-009**: JSON parse fallback stuffs error text into 'needsWork' narrative
- **R2 QUAL-019**: Health-analysis JSON parse failure surfaces model output verbatim to user

### [MEDIUM] quality - `lib/codeAnalysis/analyze.ts:39`
- **R1 QUAL-013**: MAX_FILE_BYTES / file-cap constants duplicated across walkers
- **R2 QUAL-006**: SKIP_DIRS set duplicated across analyze.ts, graph.ts, secretsScan.ts

### [MEDIUM->HIGH] quality - `lib/github.ts:404`
- **R1 QUAL-014**: analyzeRepo function spans 250 lines with deeply nested error paths
- **R2 QUAL-005**: analyzeRepo() is a 250-line orchestrator function

### [MEDIUM] quality - `lib/codeAnalysis/plugins/javascript.ts:1`
- **R1 QUAL-016**: Per-language plugins range 28k-42k bytes with parallel structure but ad-hoc helpers
- **R2 QUAL-014**: parseJsDirect is a single 800-line walker function

### [MEDIUM->LOW] quality - `lib/rateLimit.ts:97`
- **R1 QUAL-017**: cleanupExpired only sweeps 5 buckets per call — useless under load
- **R2 QUAL-028**: Rate-limit cleanup samples only 5 keys, never converges on dense Maps

### [MEDIUM->LOW] quality - `lib/codeAnalysis/blastRadius.ts:318`
- **R1 QUAL-019**: BfsEntry.filePath holds a function id, not a file path
- **R2 QUAL-023**: BfsEntry property `filePath` actually carries an encoded function id

### [MEDIUM] security - `lib/ownerId.ts:64`
- **R1 SEC-006**: Math.random fallback for owner-id when crypto.randomUUID is unavailable
- **R2 SEC-015**: Math.random() fallback used to generate UUID owner-ids when crypto.randomUUID missing

### [MEDIUM] security - `lib/gitLog.ts:112`
- **R1 SEC-007**: Owner/repo interpolated into clone URL with permissive validation
- **R2 SEC-007**: git clone URL built from user-supplied owner/repo — no character allowlist

### [MEDIUM] security - `app/api/sessions/[id]/health/route.ts:85`
- **R1 SEC-010**: Error responses surface raw exception messages from internal services
- **R2 SEC-010**: Upstream Anthropic API error messages are echoed to clients

### [MEDIUM] security - `lib/feedback.ts:124`
- **R1 SEC-011**: Feedback description forwarded to webhook with no markdown escaping
- **R2 SEC-012**: Feedback webhook URL not validated — SSRF / data-exfiltration vector if env is misset

### [MEDIUM] security - `lib/feedback.ts:105`
- **R1 SEC-014**: Feedback entries persist client-supplied pageUrl and userAgent verbatim
- **R2 SEC-011**: Feedback entries persist caller IP alongside email and message — PII at rest

### [MEDIUM] security - `package.json:32`
- **R1 SEC-015**: lucide-react pinned to a pre-1.0 / unmaintained version range
- **R2 SEC-017**: lucide-react pinned to ^1.9.0 — version range unusually low for a 2026 release

### [MEDIUM] security - `lib/feedback.ts:124`
- **R1 SEC-016**: Outbound webhook fetch has no timeout — can stall request thread on a hung consumer
- **R2 SEC-013**: Webhook POST uses no timeout and no abort signal

### [LOW] bugs - `lib/codeAnalysis/analyze.ts:187`
- **R1 BUG-019**: walkAndRead can exceed maxFiles by one entry
- **R2 BUG-021**: prepareForRepo failures logged but swallowed — per-plugin index missing without skip reason

### [LOW->HIGH] performance - `lib/graph.ts:950`
- **R1 PERF-025**: Python import fallback does full byPath.keys() scan
- **R2 PERF-013**: Python resolver fuzzy-matches by scanning all byPath keys

### [LOW] quality - `app/api/feedback/route.ts:86`
- **R1 QUAL-024**: console.error here is correct; the eslint-disable comment is the smell
- **R2 QUAL-025**: Feedback rate-limit error shape differs from every other route

### [LOW] security - `app/layout.tsx:79`
- **R1 SEC-019**: Plausible analytics script loaded without Subresource Integrity
- **R2 SEC-019**: Third-party Plausible script loaded with no SRI

## Round 1 only

Not re-flagged by round 2. Could be: (a) false positive in r1, (b) r2 missed it, (c) titles diverged enough to break the matcher.

- **[HIGH] bugs - BUG-001** `lib/storage.ts:95` - Non-atomic session writes corrupt on concurrent refresh
- **[HIGH] bugs - BUG-002** `app/api/debug/code-analysis/route.ts:44` - Debug endpoint accepts any GitHub URL with no rate limit or auth
- **[HIGH] bugs - BUG-003** `lib/gitLog.ts:226` - Temp git-clone directory cleanup is fire-and-forget
- **[HIGH] bugs - BUG-004** `lib/codeAnalysis/runtime.ts:35` - ensureRuntime caches rejected promise forever
- **[HIGH] bugs - BUG-005** `lib/jobs.ts:128` - processJob check-then-act race on status
- **[HIGH] performance - PERF-005** `lib/security/secretsScan.ts:266` - walkRepoForSecrets reads files sequentially during repo extraction
- **[HIGH] performance - PERF-006** `components/views/Constellation.tsx:471` - allCoChange recreated as new array reference on every render
- **[HIGH] performance - PERF-007** `components/views/FileDetailsPanel.tsx:32` - commitsForFile uses Array.includes inside filter — O(commits * hotspotCommits)
- **[HIGH] performance - PERF-009** `components/views/Constellation.tsx:21` - Full d3 bundle imported with `import * as d3 from 'd3'`
- **[HIGH] quality - QUAL-002** `lib/signals.ts:89` - METADATA_BASENAMES/METADATA_PATTERNS/isMetadataFile duplicated verbatim
- **[HIGH] quality - QUAL-003** `lib/graph.ts:30` - SKIP_DIRS list (17 entries) duplicated across three walkers
- **[HIGH] quality - QUAL-004** `components/views/CodePanel.tsx:1` - 1768-line component file with deeply nested view logic
- **[HIGH] security - SEC-004** `app/api/sessions/route.ts:29` - GET /api/sessions exposes every session on the instance (no filter, no auth)
- **[MEDIUM] bugs - BUG-007** `lib/rateLimit.ts:97` - cleanupExpired iterates first 6 keys, not 5 random ones
- **[MEDIUM] bugs - BUG-009** `lib/graph.ts:1043` - computeLayers recursion stack-overflows on deep dep chains
- **[MEDIUM] bugs - BUG-010** `components/views/CommitActivity.tsx:26` - Division by zero when all commit counts are zero
- **[MEDIUM] bugs - BUG-011** `components/views/ArchitecturePanel.tsx:184` - Clipboard write rejection is swallowed but not caught
- **[MEDIUM] bugs - BUG-012** `components/RepoInputForm.tsx:164` - pollJob continues after component unmount
- **[MEDIUM] bugs - BUG-013** `components/views/CodePanel.tsx:248` - useEffect missing dependency on cg.fileComplexity
- **[MEDIUM] bugs - BUG-016** `lib/github.ts:52` - parseRepoUrl accepts arbitrary path segments as 'owner/repo'
- **[MEDIUM] bugs - BUG-017** `lib/codeAnalysis/blastRadius.ts:365` - BFS hop initialization skews entryCount accounting at the cap
- **[MEDIUM] performance - PERF-012** `components/views/Constellation.tsx:729` - authorTintFor recreated each render, used inside rfNodes useMemo
- **[MEDIUM] performance - PERF-013** `components/views/Constellation.tsx:833` - selectedHotspot computed with Array.find on every render (no memo)
- **[MEDIUM] performance - PERF-014** `lib/depsHealth/ecosystems/npm.ts:31` - Full npm registry JSON fetched per package (megabytes for popular deps)
- **[MEDIUM] performance - PERF-015** `lib/storage.ts:43` - Snapshots written via blocking writeFile, no chunking, on the request path
- **[MEDIUM] performance - PERF-016** `lib/github.ts:411` - downloadTarballArchive buffers entire repo tarball in memory
- **[MEDIUM] performance - PERF-017** `mcp/cache.ts:67` - MCP cache: FIFO eviction at 8 entries forces evict-on-second-repo
- **[MEDIUM] performance - PERF-018** `lib/codeAnalysis/parse.ts:182` - findEnclosingFunction is O(calls * functions) for call attribution
- **[MEDIUM] performance - PERF-019** `components/views/CodePanel.tsx:263` - computeTestCoverage + findDuplicateGroups recomputed on every cg ref change
- **[MEDIUM] quality - QUAL-006** `lib/graph.ts:1279` - Unused imports kept alive with 'void' suppressions
- **[MEDIUM] quality - QUAL-007** `lib/signals.ts:18` - Unused type imports (OutdatedDep, VulnerableDep, DeprecatedDep)
- **[MEDIUM] quality - QUAL-010** `lib/jobs.ts:144` - Mixed error-handling: silent skip on parse failures, console-only on processJob errors
- **[MEDIUM] quality - QUAL-011** `components/views/Constellation.tsx:30` - EXT_COLORS/EXT_STYLE file-extension palettes duplicated
- **[MEDIUM] quality - QUAL-012** `lib/graph.ts:12` - Regex-based parser pipeline marked deprecated yet still actively used
- **[MEDIUM] quality - QUAL-015** `components/views/Constellation.tsx:1` - 1138-line view component with layout algorithm + filter UI + time-scrubber inline
- **[MEDIUM] quality - QUAL-018** `lib/graph.ts:187` - GitHub API failures absorbed silently in three places, each different
- **[MEDIUM] quality - QUAL-020** `lib/intelligence/classCanvas.ts:94` - DEFAULT_MAX_CLASSES = 250 duplicated between classCanvas + classDiagram
- **[MEDIUM] security - SEC-008** `lib/codeAnalysis/analyze.ts:213` - Walker follows symlinks during repo analysis with no protection
- **[MEDIUM] security - SEC-009** `app/api/jobs/[id]/route.ts:14` - GET /api/jobs/[id] returns the full Job record (including ownerId) without ownership check
- **[MEDIUM] security - SEC-012** `lib/aiBudget.ts:28` - Daily AI budget kill-switch is process-local and resets on every deploy
- **[MEDIUM] security - SEC-013** `app/api/sessions/[id]/summary/route.ts:17` - AI summary endpoint has no ownership check — anyone can spend the budget on any session
- **[MEDIUM] security - SEC-017** `lib/security/patterns.ts:102` - JWT pattern regex has unbounded segment lengths (mild ReDoS risk)
- **[LOW] bugs - BUG-018** `lib/aiBudget.ts:32` - nextUtcMidnight returns yesterday's midnight in extreme DST/leap edge
- **[LOW] bugs - BUG-020** `lib/github.ts:187` - Per-commit fetch failures swallowed with no diagnostics
- **[LOW] bugs - BUG-021** `lib/codeAnalysis/codeGraph.ts:248` - basenameNoExt drops dot-prefix files inconsistently
- **[LOW] bugs - BUG-022** `lib/storage.ts:67` - listSessions silently drops corrupted session files
- **[LOW] bugs - BUG-023** `components/CommandPalette.tsx:79` - useMemo on snapshot can include functions list ordered by reference
- **[LOW] bugs - BUG-024** `lib/feedback.ts:81` - clampContext '|| undefined' coerces 0-length email to undefined silently
- **[LOW] bugs - BUG-025** `lib/healthAnalysis.ts:86` - Non-JSON model output dumps raw text into needsWork field
- **[LOW] performance - PERF-023** `lib/rateLimit.ts:97` - Rate-limit cleanup samples only 5 keys; buckets Map can grow under attack
- **[LOW] performance - PERF-024** `components/views/Constellation.tsx:416` - packByFolder re-sorts each folder's files on every layout call
- **[LOW] quality - QUAL-021** `mcp/server.ts:20` - Stale server.ts comment says 'Five tools' but seven are registered
- **[LOW] quality - QUAL-022** `lib/intelligence/healthSummary.ts:4` - Stale comment claims 21 deterministic signals; signals.ts has 17
- **[LOW] quality - QUAL-023** `components/views/Constellation.tsx:453` - ConstellationInner manages 10 useState hooks
- **[LOW] quality - QUAL-025** `lib/storage.ts:11` - Captured-at-import DATA_DIR breaks process-env-late tests
- **[LOW] security - SEC-018** `lib/storage.ts:19` - Session id collisions are possible at scale — nanoid(10) gives only 10 chars
- **[LOW] security - SEC-020** `lib/graph.ts:247` - tar.x runs without strict mode / explicit overwrite controls
- **[LOW] security - SEC-021** `lib/feedbackTypes.ts:72` - Email validation regex too permissive (allows control chars + multiple @ before TLD)
- **[LOW] security - SEC-022** `lib/jobs.ts:151` - Job error field carries raw exception messages from analyze pipeline

## Round 2 only

New in round 2. UI/UX findings are entirely here (no UI/UX agent in r1).

- **[CRITICAL] performance - PERF-003** `lib/graph.ts:324-347` - readCodeFiles awaits fs.stat + fs.readFile sequentially for every file
- **[HIGH] bugs - BUG-001** `lib/graph.ts:235` - Tarball downloaded entirely into a Buffer — OOM on multi-GB repos
- **[HIGH] bugs - BUG-002** `lib/graph.ts:247` - Tar extraction has no decompressed-size cap — disk-exhaustion vector
- **[HIGH] bugs - BUG-003** `lib/security/secretsScan.ts:72` - Secret scanner's `continue fileLoop` skips remaining patterns on the same file — dead-code for late patterns on dense files
- **[HIGH] bugs - BUG-004** `components/SessionToolbar.tsx:128` - Refresh pollJob runs indefinitely after navigation/unmount (second occurrence of round-1 BUG-012 pattern)
- **[HIGH] bugs - BUG-005** `components/views/PRFlow.tsx:95` - Invalid PR createdAt yields NaN duration → 'NaNm' display + sort instability
- **[HIGH] bugs - BUG-006** `lib/depsHealth/ecosystems/npm.ts:31` - fetchNpmMeta encodes scoped packages as `%40scope%2Fname` — every scoped dep silently fails
- **[HIGH] performance - PERF-005** `lib/jobs.ts:225-257` - recoverOrphanedJobs reads every job file sequentially on every fresh request
- **[HIGH] performance - PERF-007** `app/session/[id]/page.tsx:123-154` - Overview page recomputes findDuplicateGroups and computeTestCoverage twice per render
- **[HIGH] performance - PERF-008** `lib/signals.ts:220-262` - hasTestCoverage walks all fileGraph.edges per hotspot (O(hotspots*edges))
- **[HIGH] performance - PERF-010** `components/views/DependencyCanvas.tsx:133-137` - FileNode onClick is an inline arrow — memo can't prevent re-renders
- **[HIGH] performance - PERF-011** `components/views/PRFlow.tsx:178-190` - PRFlow runs d3-sankey layout on every render (outside useMemo)
- **[HIGH] quality - QUAL-001** `app/api/sessions/[id]/summary/route.ts:62-91` - AI summary endpoint mutates session without ownership check
- **[HIGH] quality - QUAL-002** `mcp/tools/analyzeRepo.ts:131-152` - Identical jsonResult/errorResult helpers copy-pasted into all 7 MCP tools
- **[HIGH] quality - QUAL-003** `components/views/CodePanel.tsx:1-1768` - CodePanel.tsx is 1,768 lines containing the entire Code tab
- **[HIGH] quality - QUAL-004** `app/api/sessions/[id]/summary/route.ts:17-92` - AI route boilerplate duplicated between summary and health endpoints
- **[HIGH] security - SEC-002** `app/api/sessions/[id]/route.ts:23` - Legacy sessions without ownerId are open to anyone for delete/rename
- **[HIGH] security - SEC-005** `lib/github.ts:535` - Server logs full error messages and stack traces from analyzeRepo to stderr
- **[HIGH] ui-ux - UX-001** `components/views/DependencyCanvas.tsx:133` - FileNode is a clickable div without role or keyboard handler
- **[HIGH] ui-ux - UX-002** `components/views/Constellation.tsx:202` - Constellation FileNode is a clickable div without role or keyboard handler
- **[HIGH] ui-ux - UX-003** `components/CommandPalette.tsx:212` - Command palette modal lacks dialog semantics and focus trap
- **[HIGH] ui-ux - UX-004** `components/FeedbackModal.tsx:136` - Feedback modal lacks dialog semantics and focus management
- **[HIGH] ui-ux - UX-005** `components/ShareCardModal.tsx:77` - Share card and Contributor Wrapped modals lack dialog ARIA + use literal ✕ glyph button
- **[HIGH] ui-ux - UX-006** `components/SessionToolbar.tsx:139` - Destructive delete uses native window.confirm()
- **[HIGH] ui-ux - UX-007** `components/RepoInputForm.tsx:208` - Repo URL input uses type="text" and lacks inline validation
- **[HIGH] ui-ux - UX-008** `components/AdaptiveHome.tsx:86` - Hydration switch can flash MarketingHome before WorkspaceHome
- **[MEDIUM] bugs - BUG-007** `lib/depsHealth/tree.ts:39` - fetchRepoTree ignores `data.truncated` flag — silent partial dep-health analysis
- **[MEDIUM] bugs - BUG-010** `mcp/cache.ts:174` - setCached awaits the disk write — every MCP analyze_repo response blocked by ~MB-write I/O
- **[MEDIUM] bugs - BUG-011** `lib/codeAnalysis/duplicates.ts:62` - Duplicate detection silently skips bodyHash-less functions — false 'no duplicates' for regex-fallback languages
- **[MEDIUM] bugs - BUG-012** `lib/codeAnalysis/blastRanking.ts:167` - fromContainerType always undefined in encodeFn — recursive self-calls double-count as direct callers
- **[MEDIUM] bugs - BUG-013** `components/views/Constellation.tsx:610` - Autoplay useEffect re-creates setTimeout on every timeIndex change — stale timer can leak under rapid pause/play
- **[MEDIUM] bugs - BUG-014** `components/ContributorWrappedModal.tsx:514` - download(): rapid clicks across cards race — finally always sets downloading=null even when another download started
- **[MEDIUM] bugs - BUG-015** `lib/feedbackTypes.ts:72` - Email regex `/^.+@.+\..+$/` accepts injection-laden inputs that downstream webhook treats as Discord/Slack markdown
- **[MEDIUM] bugs - BUG-017** `components/views/Constellation.tsx:836` - maxChurn defaults to 1 when scrubber filters all hotspots — slider becomes a 1..1 dead control
- **[MEDIUM] performance - PERF-014** `lib/codeAnalysis/astHash.ts:38-45` - FNV-1a hashing uses BigInt — significantly slower than 32-bit math
- **[MEDIUM] performance - PERF-015** `components/CommandPalette.tsx:131-156` - Command palette filters allItems on every keystroke without indexing
- **[MEDIUM] performance - PERF-017** `lib/github.ts:513-575` - Tarball is downloaded, written to disk, then re-read for extraction (extra disk write)
- **[MEDIUM] performance - PERF-020** `components/views/ClassCanvas.tsx:175-185` - ClassCanvas re-runs Dagre layout on every filter change without throttling
- **[MEDIUM] performance - PERF-021** `components/views/HotspotTreemap.tsx:7` - Star-import of d3 pulls the entire library into the client bundle
- **[MEDIUM] performance - PERF-022** `lib/storage.ts:23-127` - Sessions hold the entire snapshot history in memory and write the whole file per append
- **[MEDIUM] performance - PERF-023** `lib/depsHealth/index.ts:50-65` - Plugins run sequentially even though they're independent
- **[MEDIUM] performance - PERF-024** `lib/depsHealth/index.ts:98-141` - Manifest content fetched via GET /contents one-by-one rather than from already-extracted tarball
- **[MEDIUM] quality - QUAL-007** `lib/jobs.ts:54-65` - atomicWriteJson reimplemented identically in jobs.ts and feedback.ts
- **[MEDIUM] quality - QUAL-008** `lib/signals.ts:26-32` - getDependencyHealths defined twice with same body
- **[MEDIUM] quality - QUAL-009** `lib/storage.ts:78-80` - Corrupted session files silently skipped in listSessions
- **[MEDIUM] quality - QUAL-011** `app/api/sessions/route.ts:37-55` - Rate-limit boilerplate duplicated across 4+ API routes
- **[MEDIUM] quality - QUAL-012** `app/api/sessions/[id]/summary/route.ts:1` - Zero tests for AI summary/health API routes
- **[MEDIUM] quality - QUAL-015** `lib/codeAnalysis/plugins/csharp.ts:1-905` - FQN-resolution plumbing duplicated across Java, C#, PHP plugins
- **[MEDIUM] quality - QUAL-016** `lib/github.ts:39-42` - Two separate Octokit clients with hardcoded user agent string
- **[MEDIUM] security - SEC-006** `lib/github.ts:52` - parseRepoUrl accepts owner/repo with scheme prefixes (e.g. javascript:foo/bar) — stored verbatim
- **[MEDIUM] security - SEC-008** `app/api/sessions/[id]/route.ts:42` - Stored secretFindings (file:line + preview) returned via unauthenticated GET
- **[MEDIUM] security - SEC-014** `app/session/[id]/page.tsx:197` - session.repoUrl rendered as href without scheme validation
- **[MEDIUM] security - SEC-016** `lib/ownerId.ts:33` - gv_owner_id cookie set without HttpOnly / Secure flags
- **[MEDIUM] ui-ux - UX-009** `components/views/CodePanel.tsx:1230` - Expand/collapse toggle buttons have no aria-expanded
- **[MEDIUM] ui-ux - UX-010** `components/views/HotspotTreemap.tsx:123` - Treemap SVG is unlabeled for assistive tech
- **[MEDIUM] ui-ux - UX-011** `components/SessionShell.tsx:194` - Sidebar 'Search…' button is keyboard reachable but only labelled by title attr
- **[MEDIUM] ui-ux - UX-012** `components/views/HealthSummary.tsx:273` - Status detail text relies on line-clamp + title-only fallback
- **[MEDIUM] ui-ux - UX-013** `components/SessionShell.tsx:167` - Sidebar is fixed-width 224px with no mobile fallback
- **[MEDIUM] ui-ux - UX-014** `components/views/DependencyCanvas.tsx:1` - React Flow canvases lack mobile pinch-zoom hints and touch sizing
- **[MEDIUM] ui-ux - UX-015** `components/MarketingHome.tsx:32` - Marketing hero/footer use fixed px-8 horizontal padding
- **[MEDIUM] ui-ux - UX-016** `components/RepoInputForm.tsx:312` - Loading progress is faked but not announced to assistive tech
- **[MEDIUM] ui-ux - UX-017** `components/ShareCardModal.tsx:82` - ShareCardModal uses dark+light Tailwind palette, others use TOK theme tokens
- **[MEDIUM] ui-ux - UX-018** `components/views/HotspotTreemap.tsx:96` - Hotspot color scale uses 'less diverse → more diverse' but legend doesn't explain interpretation
- **[MEDIUM] ui-ux - UX-019** `components/SessionToolbar.tsx:139` - Delete confirm doesn't mention snapshots will be lost
- **[MEDIUM] ui-ux - UX-020** `components/views/BlastRadiusPanel.tsx:40` - Domain term 'blast radius' appears unexplained on first contact
- **[MEDIUM] ui-ux - UX-021** `components/SessionShell.tsx:78` - Keyboard shortcuts not documented in-app outside palette footer
- **[MEDIUM] ui-ux - UX-022** `components/SessionNameEditor.tsx:22` - Session rename has no loading or error feedback
- **[MEDIUM] ui-ux - UX-023** `components/LandingPanel.tsx:122` - First-visit hint uses animate-pulse with no prefers-reduced-motion override
- **[LOW] bugs - BUG-018** `components/views/PRFlow.tsx:132` - median picks index Math.floor(len/2) — wrong on even-length arrays, drifts from lib/signals.ts:265
- **[LOW] bugs - BUG-020** `lib/intelligence/structuralDiff.ts:142` - fnKey uses \x1F (US) but other modules use \x1E (RS) — inconsistent separators across codebase
- **[LOW] performance - PERF-026** `components/views/DependencyCanvas.tsx:326-345` - visibleEdges and positions recompute when graph.edges identity changes even if content is the same
- **[LOW] quality - QUAL-017** `lib/github.ts:506` - CODE_ANALYSIS_TIMEOUT_MS hardcoded inside analyzeRepo
- **[LOW] quality - QUAL-018** `lib/jobs.ts:264-290` - Test-only helpers exported as part of the public module surface
- **[LOW] quality - QUAL-021** `components/views/CodePanel.tsx:186-248` - Mount-only useEffect with searchParams dependency that ignores subsequent changes
- **[LOW] quality - QUAL-022** `mcp/buildServer.ts:41` - Server version pinned in source; drifts from package.json
- **[LOW] quality - QUAL-024** `lib/gitLog.ts:130-135` - Generic git-clone failure surfaces 200 chars of stderr to UI
- **[LOW] quality - QUAL-026** `lib/github.ts:478` - Magic '120' for hotspot cap with rationale only in comment
- **[LOW] quality - QUAL-027** `lib/codeAnalysis/plugins/java.ts:115-125` - Tree-sitter QUERIES object kept 'for reference + tests' but referenced only by self-comment
- **[LOW] quality - QUAL-029** `app/api/debug/code-analysis/route.ts:1-15` - Debug endpoint mounted on production routes with no auth gate
- **[LOW] quality - QUAL-030** `mcp/cache.ts:25-26` - MCP cache imports AnalysisSnapshot type via relative path from app source tree
- **[LOW] security - SEC-018** `mcp/cache.ts:50` - SHA-1 used to derive cache key from repoUrl
- **[LOW] security - SEC-020** `eval/.env.example:2` - .env.example contains realistic-shaped placeholder API keys
- **[LOW] security - SEC-021** `components/views/PackagesPanel.tsx:41` - Unknown ecosystem falls through to google.com search URL — open-redirect-adjacent
- **[LOW] security - SEC-022** `components/MarketingHome.tsx:146` - External links use rel="noopener" but not rel="noopener noreferrer"
- **[LOW] ui-ux - UX-024** `components/SessionShell.tsx:261` - Missing main landmark / skip-nav link
- **[LOW] ui-ux - UX-025** `components/views/HealthSummary.tsx:130` - Eyebrow labels mix Title Case and sentence case
- **[LOW] ui-ux - UX-026** `components/views/CodePanel.tsx:1126` - Mixed spacing scale across HeavyFilesList, TopFunctionsList, and BlastSection
- **[LOW] ui-ux - UX-027** `components/RepoInputForm.tsx:229` - Submit button label uses ellipsis-arrow mix and en-dash placeholder
- **[LOW] ui-ux - UX-028** `components/SessionToolbar.tsx:215` - Share menu and overflow menu lack ARIA disclosure + keyboard arrow navigation
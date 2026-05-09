# gitvision-eval

A/B evaluation harness for the **gitVision** MCP. Same prompt, same model, but
toggle the MCP on/off — then score the two outputs against deterministic ground
truth from gitVision itself.

## What it measures

The eval scores six A-criteria (objective, computed against ground truth), four
B-criteria (LLM-as-judge), and three C-criteria (operational cost):

| ID | Criterion | Source | Higher better? |
|----|-----------|--------|----------------|
| A1 | Precision (named entities matching truth) | scorer.py | yes |
| A2 | Hallucination rate (mentioned but not in truth) | scorer.py | no |
| A3 | Recall (truth items the LLM named) | scorer.py | yes |
| A4 | Numeric error (mean abs diff vs truth numbers) | scorer.py | no |
| A5 | Specificity (count of named entities) | scorer.py | yes |
| A6 | Consistency (stdev across runs) | scorer.py | no |
| B1 | Actionability | judge.py (Opus 4.7) | yes |
| B2 | Clarity | judge.py | yes |
| B3 | Specificity (judge view) | judge.py | yes |
| B4 | False-positive count | judge.py | no |
| C1 | Latency | runner.py | no |
| C2 | Tokens (input + output) | runner.py | no |
| C3 | Tool-call count | runner.py | informational |

The premise: gitVision's deterministic extraction *is* the ground truth. Without
the MCP, Claude must invent answers from training data — that's exactly where
hallucination shows up. With the MCP, it should be grounded in real signals.

## Layout

```
gitvision-eval/
├── prompts.yaml          # 7 test scenarios (see file)
├── mcp_session.py        # stdio client for the gitVision MCP
├── runner.py             # runs each prompt with/without MCP, N times
├── ground_truth.py       # calls gitVision tools directly to capture truth
├── scorer.py             # A-criteria scoring (regex extraction + set ops)
├── judge.py              # B-criteria scoring (LLM-as-judge with Opus 4.7)
├── report.py             # renders runs/<ts>/report.md from scores + judges
└── runs/<timestamp>/
    ├── manifest.json
    ├── no_mcp/<prompt_id>__run<n>.json
    ├── with_mcp/<prompt_id>__run<n>.json
    ├── truth/<prompt_id>.json
    ├── scores.json
    ├── judge_scores.json
    └── report.md
```

## Setup

### 1. Install Python deps with uv

```bash
cd gitvision-eval
uv sync
```

If you don't use `uv`, you can install with pip:

```bash
pip install anthropic mcp pyyaml python-dotenv rich httpx
```

### 2. Build the gitVision MCP server

The MCP server is TypeScript. Build it once so we can spawn the compiled JS:

```bash
cd <gitvision repo>
npm install
npx tsc -p mcp/tsconfig.json
```

The compiled entry point is `mcp/dist/mcp/server.js` (gitVision's `package.json`
declares this as its `bin`). If your build outputs elsewhere, update
`GITVISION_MCP_ARGS` in `.env` accordingly. Verify with:

```bash
node mcp/dist/mcp/server.js   # should hang waiting for stdio JSON-RPC; Ctrl+C to exit
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env:
#   - ANTHROPIC_API_KEY
#   - GITHUB_TOKEN (gitVision needs it to fetch repos)
#   - GITVISION_REPO_PATH (absolute path to your gitvision checkout)
```

## Running the eval

The pipeline is four stages — each writes to the same `runs/<timestamp>/` dir:

```bash
# 1. Capture deterministic ground truth from gitVision
uv run python ground_truth.py
# Note the timestamp it printed: e.g. 20260508T193012Z

# 2. Run the A/B comparison (uses the same timestamp dir if EVAL_TIMESTAMP set,
#    otherwise creates its own — easier to set it explicitly).
EVAL_TIMESTAMP=20260508T193012Z uv run python runner.py

# 3. Score with deterministic A-criteria
uv run python scorer.py runs/20260508T193012Z

# 4. Score with LLM-as-judge B-criteria (uses Opus 4.7 — costs more)
uv run python judge.py runs/20260508T193012Z

# 5. Render the report
uv run python report.py runs/20260508T193012Z
```

Or, in one go (after step 1 has captured truth):

```bash
TS=$(date -u +%Y%m%dT%H%M%SZ)
EVAL_TIMESTAMP=$TS uv run python ground_truth.py
EVAL_TIMESTAMP=$TS uv run python runner.py
uv run python scorer.py runs/$TS
uv run python judge.py runs/$TS
uv run python report.py runs/$TS
```

The report lives at `runs/<timestamp>/report.md`.

## Tuning

- **Cost control:** drop `EVAL_RUNS_PER_PROMPT` from 3 to 1 for a quick check
  (you lose the A6 consistency metric but everything else still works).
- **Skipping the judge:** `judge.py` is the most expensive step (Opus calls).
  `report.py` works without `judge_scores.json` — it just omits the B-rows.
- **Cheaper judge:** set `JUDGE_MODEL=claude-sonnet-4-6` to use Sonnet for
  judging. Not as discerning, but ~5x cheaper.
- **Different repo:** set `TARGET_REPO_URL` and `TARGET_REPO_SUBDIR` in `.env`.

## Caveats

- The scorer's regex-based extraction is intentionally simple. It catches file
  paths and identifier-like names but won't perfectly disambiguate. It's a
  signal, not a perfect oracle. Manual spot-check the high/low scoring runs.
- A2 (hallucination) treats anything not in ground truth as a hallucination,
  which over-penalizes legitimate-but-uncovered mentions (e.g., framework names
  the truth payload doesn't include). Read alongside B4 for a sanity check.
- The `with_mcp` variant is bound to a 12-hop agentic loop. If a prompt makes
  Claude loop forever, raise `MAX_TOOL_HOPS` in `runner.py`.
- gitVision's MCP caches `analyze_repo` for 10 minutes per repo. Subsequent
  ground-truth runs and runner runs will reuse the cached session for free.

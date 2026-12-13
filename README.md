<div align="center">

# LLM Testbench

**Local multi-benchmark workbench for LLM evaluation**

[![Release](https://img.shields.io/github/v/release/bashrusakh/llm-testbench?sort=semver&style=flat-square)](https://github.com/bashrusakh/llm-testbench/releases)
[![Local first](https://img.shields.io/badge/local--first-yes-22c55e?style=flat-square)](https://github.com/bashrusakh/llm-testbench)
[![Tests](https://img.shields.io/badge/tests-187%20passing-22c55e?style=flat-square)](https://github.com/bashrusakh/llm-testbench)
[![No Docker](https://img.shields.io/badge/docker-not%20required-64748b?style=flat-square)](https://github.com/bashrusakh/llm-testbench)

<img src="docs/screenshots/overview.png" alt="LLM Testbench — endpoint configuration and model selection" width="900" style="border-radius:8px">

*Endpoint configuration · Model discovery · Benchmark selection*

</div>

---

Compare local LLMs on speed and SQL accuracy, with lightweight local fixture packs for future coding and instruction checks — no cloud, no containers, no dataset downloads. Point it at any OpenAI-compatible server and get results in seconds.

## Contents

- [Features](#features)
- [Benchmarks](#benchmarks)
- [Quick Start](#quick-start)
- [Screenshots](#screenshots)
- [Workflow](#workflow)
- [⚠️ Sampling settings live on the LLM server](#%EF%B8%8F-sampling-settings-live-on-the-llm-server-not-here-since-v022) — **read this before comparing pre-v0.2.2 results to anything**
- [Speed Metrics](#speed-metrics)
- [SQL Accuracy](#sql-accuracy)
- [API](#api)
- [Repository Layout](#repository-layout)
- [Development](#development)
- [Changelog](CHANGELOG.md)

---

## Features

| | |
|---|---|
| ⚡ **Speed** | TTFT, total time, prompt tokens, completion tokens, decode TPS |
| 🗄️ **SQL Accuracy** | DuckDB execution against local AdventureWorks fixtures, tool-call and grammar modes |
| 📦 **Coding & Schema** | Tiny Python coding tasks and JSON schema instruction-following fixtures |
| 📼 **Prompt Replay** | Fixed prompts for fast local regressions — required / optional / forbidden checks |
| 💾 **Exports** | JSONL, CSV, TSV, summary JSON, manifest JSON, dashboard aggregate |
| 🔌 **Endpoints** | LM Studio, llama.cpp, Ollama, and any OpenAI-compatible server |

---

## Benchmarks

| Module | Status | What it measures |
|---|---|---|
| **Speed** | ✅ Startable | TTFT, total time, prompt/completion tokens, prefill TPS, decode TPS |
| **SQL Accuracy** | ✅ Startable | SQL generation correctness against local DuckDB fixtures |
| **Coding Micro** | 🔶 Fixture-ready | Python coding tasks with syntax and static checks |
| **JSON Schema** | 🔶 Fixture-ready | Instruction following scored by JSON parsing and schema-lite checks |
| **Prompt Replay** | 🔶 Fixture-ready | Fixed prompts for fast local regression comparisons |

Fixture-ready modules are wired to the metadata and validation endpoints and can be connected to live generation without changing their fixture format.

---

## Quick Start

**Windows:**
```bat
run.bat
```

**Linux / macOS:**
```bash
./run.sh
```

Use the Python version declared in [`.python-version`](.python-version) (current stable release). Older release lines are not supported. If an existing `.venv` uses an older line, recreate it with the current interpreter.

The launcher creates a virtual environment, installs `python/requirements.txt`, starts the backend, and opens:

```
http://127.0.0.1:8765/
```

Optional flags:
```bash
./run.sh --host 127.0.0.1 --port 8765 --log-level INFO
```
```bat
run.bat --host 127.0.0.1 --port 8765 --log-level INFO
```

---

## Screenshots

### SQL Accuracy — Live Results

<img src="docs/screenshots/results.png" alt="SQL accuracy benchmark — live pass/fail grid" width="900" style="border-radius:8px">

*Per-question pass/fail grid across TRIVIAL → EASY → MEDIUM → HARD.*

### History & Exports

<img src="docs/screenshots/history.png" alt="Benchmark history with saved local runs and export actions" width="900" style="border-radius:8px">

*Saved runs with one-click JSONL, CSV, TSV, Manifest, and Summary JSON exports.*

---

## Workflow

1. Start a local inference server — LM Studio, llama.cpp, Ollama, or any OpenAI-compatible endpoint.
2. Open LLM Testbench at `http://127.0.0.1:8765/`.
3. **Scan Local** to auto-discover endpoints, or **+ Manual** to enter a base URL.
4. Click **Discover Models** and select the models to benchmark.
5. Choose benchmark modules and execution mode (sequential / parallel).
6. Hit **Start** and watch live results stream in.
7. Export saved runs from the history panel — JSONL, CSV, TSV, or Summary.

---

## ⚠️ Sampling settings live on the LLM server, not here (since v0.2.2)

LLM Testbench does **not** send `temperature`, `top_p`, `presence_penalty`, or `frequency_penalty` in any payload. Your sampling config has to live on the LLM-server side — model settings in **LM Studio**, the `Modelfile` `PARAMETER` lines in **Ollama**, `--temp` / `--top-p` flags in **llama.cpp**, the model's `generation_config.json` in **vLLM**, etc.

**Why:** before v0.2.2 we pushed our own values into every request. On OpenAI-compatible servers the client-sent value **replaces** the model's registered preset, so whatever you configured on the server side was being silently discarded.

**The SQL benchmark in particular was broken by this:** the tool-calling path was pinned to `temperature: 0.1` (near-deterministic). When the model produced wrong SQL and DuckDB returned a `BinderException`, the retry loop fed the error back and asked for a fix — but at temperature 0.1 the model regenerated **the same wrong SQL**, ate the `MAX_TOOL_CALLS=10` budget, and recorded the question as `stop_reason=tool_call_limit`. Looked like a model failure; was actually our payload override. See the v0.2.2 entry in [CHANGELOG.md](CHANGELOG.md) for the full breakdown.

**What to do:**
- Pre-v0.2.2 benchmark numbers comparing models are partly compromised — re-run anything you care about.
- If you want strict determinism for reproducibility, set `temperature=0` on the server side. Just understand the SQL retry loop will degrade the way described above.
- For benchmarking, whatever sampling preset the model authors recommend is usually saner than forcing a value.

---

## Speed Metrics

The live speed path runs through `BenchmarkServer._run_single_benchmark`. `SpeedAdapter` is metadata-only and raises instead of returning a placeholder, so it cannot silently report phantom passes.

**OpenAI-compatible** — decode TPS is calculated from streamed completion tokens over post-first-token stream time.

**Ollama** — decode TPS uses `eval_count / eval_duration`, excluding model load and prompt evaluation time.

Use `warmup_runs > 0` to keep cold model-loading time out of measured runs.

---

## SQL Accuracy

Supports tool-calling and grammar-style SQL generation modes. Additional controls:

- **Thinking mode** — off, on, or both
- **Reasoning effort** — provider default, none, minimal, low, medium, high, xhigh
- **Per-question timeout** and stop/reload recovery
- **Mismatch details** — row count, columns, first row, generated SQL
- **Run comment** — optional free-form note (max 1000 chars) saved with the
  run, visible in the History table's `Comment` column and as a 📝 banner in
  the Live Results card when the run is opened. Survives all re-renders
  (`renderResults`, `setResultsTableMode`, `closeHistoryView`, the poll loop
  history-view path) so a comment set on the live run is never lost.

`Provider default (omit)` does not send a reasoning field. `none` sends an explicit request to disable reasoning. Servers that reject unknown reasoning fields get an automatic retry without it.

---

## API

```
GET /api/benchmark/contract
GET /api/benchmark/modules
GET /api/benchmark/modules/{module_id}
GET /api/benchmark/modules/{module_id}/adapter
GET /api/benchmark/presets
GET /api/benchmark/presets/{preset_id}
GET /api/benchmark/dashboard
GET /api/fixtures
GET /api/fixtures/validate
```

Saved run exports:

```
GET /api/benchmark/{job_id}/results.jsonl
GET /api/benchmark/{job_id}/results.csv
GET /api/benchmark/{job_id}/results.tsv
GET /api/benchmark/{job_id}/summary.json
GET /api/benchmark/{job_id}/manifest.json
GET /api/benchmark/summaries
```

---

## Repository Layout

```
llm-testbench/
├── index.html                  # Single-page browser UI
├── run.bat / run.sh            # Cross-platform launchers
├── python/
│   ├── server.py               # Backend API and benchmark orchestration
│   ├── adapter.py              # Benchmark adapter ABC + Speed / SQL adapters
│   ├── sql_benchmark.py        # SQL benchmark runner
│   └── local_benchmarks.py     # Local fixture loaders, validators, and scorers
├── sql_benchmark_data/         # SQL questions and AdventureWorks tables
├── coding_data/                # Tiny Python coding tasks
├── json_schema_data/           # JSON instruction-following tasks
├── prompt_replay_data/         # Fixed regression prompts
├── docs/screenshots/           # README screenshots
└── tests/                      # Backend, adapter, fixture, dashboard, and frontend tests
```

---

## Development

Install dependencies:

```bash
python -m pip install -r python/requirements.txt pytest
```

Run the test suite (187 tests):

```bash
python -m pytest tests -q
```

Run the backend directly:

```bash
python -m python.server
```

---

## Scope

**In scope** — local model endpoints, small repository-owned fixtures, deterministic local tests, simple adapter and API contracts, fast smoke and comparison runs.

**Out of scope** — Terminal-Bench; SWE-bench / SWE-rebench / Multi-SWE-bench / SWE-agent / OpenHands / SWE-ReX; WebArena / OSWorld / CodeClash / GAIA / tau-bench; LiveCodeBench and BigCodeBench as external integrations; Docker orchestration, browser farms, desktop VMs, remote services, large downloaded benchmark datasets.

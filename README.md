# Training Strategy Assistant

![teaser](progress.png)

Training Strategy Assistant is a CLI tool for diagnosing model training problems and planning the smallest useful experiments from logs, configs, and code.

It is not an endless auto-tuning loop. It is a problem-driven assistant for real training workflows.

Use it to diagnose:

- loss that does not go down
- validation that plateaus or regresses
- learning rate schedules that look wrong
- throughput or memory bottlenecks
- the next 1 to 3 experiments worth running

Core capabilities:

- package a training issue into a compact case bundle
- inspect the evidence in a consistent format
- generate a ready-to-use agent prompt for diagnosis and experiment planning

Minimal quick start:

```bash
uv sync
uv run tsa --help
uv run tsa init-case --goal "stabilize training" --log /path/to/train.log --outdir cases/my-case
```

## Who It Is For

- researchers debugging unstable or inefficient training runs
- ML engineers who want structured experiment planning instead of blind tuning
- agent-first workflows where logs, configs, and code need to be packaged into a reproducible handoff

## Product workflow

The intended workflow is:

1. collect the evidence for one concrete training problem
2. package it into a compact case bundle
3. ask the assistant to diagnose the issue
4. run only the smallest justified experiment set
5. keep the result summary with the case

## What it is

- A lightweight single-file training sandbox in `train.py`
- A fixed evaluation and data-prep harness in `prepare.py`
- An agent operating guide in `program.md`
- A multi-command `tsa` CLI for packaging and inspecting cases
- A local experiment log in `results.tsv`

The current default training rig is still a compact GPT pretraining setup on one device, because that makes strategy experiments cheap and comparable. But the working style is now centered on diagnosis and targeted optimization, not open-ended search.

## Working modes

### Mode A: Use this repo directly

Use the bundled training rig when you want a compact environment for testing:

- learning rate schedules
- optimizer settings
- batch size and grad accumulation
- short-run architecture tweaks
- MPS / macOS training behavior

### Mode B: Use it as a strategy assistant for another project

Bring your own:

- training logs
- config files
- metric summaries
- code snippets
- profiler output

In this mode, the assistant should reason about your real project first, and use this repository only as a sandbox or reference when helpful.

## Quick start

Requirements:

- Python 3.10+
- [uv](https://docs.astral.sh/uv/)
- Apple Silicon Mac with MPS, CPU, or a supported single-GPU environment

Install dependencies:

```bash
uv sync
```

The CLI is exposed as:

```bash
uv run tsa --help
```

Prepare the local data and tokenizer cache:

```bash
uv run prepare.py
```

Run a short local experiment:

```bash
uv run train.py
```

The default cache location is `~/.cache/training-strategy-assistant`.

Build a case bundle from a real training issue:

```bash
uv run tsa init-case \
  --goal "stabilize early training and reduce loss spikes" \
  --log /path/to/train.log \
  --config /path/to/config.yaml \
  --code /path/to/train.py \
  --notes /path/to/notes.md \
  --outdir cases/loss-spike-001
```

This creates:

- `CASE.md`: a compact handoff document for the assistant
- `files/`: copied evidence files
- `manifest.json`: machine-readable metadata

See [`examples/loss-spike-case/CASE.md`](/Users/lyh/training-strategy-assistant/examples/loss-spike-case/CASE.md) for a concrete example bundle.

Inspect a bundle:

```bash
uv run tsa inspect-case cases/loss-spike-001
```

Print a ready-to-paste assistant prompt:

```bash
uv run tsa prompt cases/loss-spike-001
```

## How to use the assistant

Open this repository with your coding agent and point it to `program.md`. A good prompt looks like:

```text
I have a training strategy problem. Read program.md, inspect my setup, diagnose the bottleneck, and propose the smallest useful experiment plan.
```

The expected workflow is:

1. Inspect the evidence
2. State a diagnosis
3. Propose a compact experiment plan
4. Run only justified experiments
5. Summarize what should be kept or discarded

## Example: real training issue

Suppose your own project shows a pattern like this:

- loss drops for the first few hundred steps
- then spikes every few hundred updates
- validation stops improving
- GPU memory is fine, so the issue probably is not OOM pressure

You package the case:

```bash
uv run tsa init-case \
  --goal "reduce recurrent loss spikes after warmup" \
  --log ~/runs/exp17/train.log \
  --config ~/runs/exp17/config.yaml \
  --code ~/src/my_model/train.py \
  --notes ~/runs/exp17/observations.md \
  --outdir cases/exp17-loss-spikes
```

Then open `cases/exp17-loss-spikes/CASE.md` and prompt your agent:

```text
Read program.md and this CASE.md. Diagnose the most likely cause of the loss spikes, propose at most 3 targeted experiments, and explain what evidence would confirm or reject each one.
```

A good assistant response should look like:

1. Diagnosis
   Example: warmup is too short and optimizer LR stays too high for the effective batch size.
2. Proposed experiments
   Example:
   - increase warmup from 200 to 1,000 steps
   - lower peak LR by 15%
   - keep all else fixed
3. Result
   Example after running:
   - spikes are reduced
   - validation improves slightly
   - throughput unchanged
4. Recommendation
   Example: keep longer warmup, discard unrelated architecture changes, then test gradient clipping only if spikes remain.

## Project structure

```text
prepare.py      one-time data prep and fixed evaluation utilities
train.py        compact training rig for short strategy experiments
program.md      operating guide for the assistant
scripts/        helper scripts for packaging cases
examples/       sample case bundles for real training problems
results.tsv     optional log of local experiments
pyproject.toml  dependencies and project metadata
```

## Design principles

- Problem-driven, not loop-driven
- Small number of high-value experiments
- Keep changes narrow when possible
- Prefer explanation and diagnosis over blind search
- Stop once the original question is answered

## Current status

This is an early independent project scaffold derived from the same family of ideas as `autoresearch`, but repurposed for practical training strategy assistance.

## License

MIT. See [`LICENSE`](/Users/lyh/training-strategy-assistant/LICENSE).

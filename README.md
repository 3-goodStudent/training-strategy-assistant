# Training Strategy Assistant

![teaser](progress.png)

Training Strategy Assistant is a small local research rig for diagnosing and improving model training behavior. It is designed for problem-driven work: you bring a concrete training issue, the assistant reads the relevant code and logs, proposes a compact experiment plan, runs only the most useful experiments, and summarizes what the evidence supports.

This project is intentionally different from an endless benchmark-chasing loop. The objective is not to blindly run trial after trial. The objective is to help with real training questions such as:

- why loss is not going down
- why validation is plateauing
- whether the learning rate schedule is wrong
- whether throughput or memory is the real bottleneck
- which 1 to 3 experiments are worth running next

## What it is

- A lightweight single-file training sandbox in `train.py`
- A fixed evaluation and data-prep harness in `prepare.py`
- An agent operating guide in `program.md`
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

Prepare the local data and tokenizer cache:

```bash
uv run prepare.py
```

Run a short local experiment:

```bash
uv run train.py
```

The default cache location is `~/.cache/training-strategy-assistant`.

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

## Project structure

```text
prepare.py      one-time data prep and fixed evaluation utilities
train.py        compact training rig for short strategy experiments
program.md      operating guide for the assistant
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

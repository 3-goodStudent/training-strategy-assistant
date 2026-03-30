#!/usr/bin/env python3
"""
Build a compact case bundle for Training Strategy Assistant.

Usage:
    python3 scripts/build_case.py \
      --goal "stabilize early training" \
      --log /path/to/train.log \
      --config /path/to/config.yaml \
      --code /path/to/train.py \
      --outdir cases/my-case
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path


def read_text(path: Path, max_lines: int | None = None) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    if max_lines is None:
        return text
    lines = text.splitlines()
    if len(lines) <= max_lines:
        return text
    return "\n".join(lines[-max_lines:])


def copy_into_bundle(src: Path, dst_dir: Path) -> Path:
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    shutil.copy2(src, dst)
    return dst


def render_case_md(
    goal: str,
    notes_text: str,
    copied_paths: dict[str, Path],
    excerpts: dict[str, str],
) -> str:
    sections = [
        "# Training Case",
        "",
        "## Goal",
        "",
        goal.strip(),
        "",
        "## Files",
        "",
    ]
    for label, path in copied_paths.items():
        sections.append(f"- {label}: `files/{path.name}`")
    if notes_text:
        sections.extend(["", "## Notes", "", notes_text.strip(), ""])
    sections.extend(
        [
            "## Assistant Task",
            "",
            "Read `program.md` and this case bundle. Then:",
            "",
            "1. diagnose the likely bottleneck or failure mode",
            "2. propose at most 3 targeted experiments",
            "3. explain the success criterion for each experiment",
            "4. recommend what to keep or discard after results come back",
            "",
            "## Evidence Excerpts",
            "",
        ]
    )
    for label, text in excerpts.items():
        sections.extend([f"### {label}", "", "```text", text.rstrip(), "```", ""])
    return "\n".join(sections).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a training diagnosis case bundle.")
    parser.add_argument("--goal", required=True, help="Concrete optimization goal for this case.")
    parser.add_argument("--log", action="append", default=[], help="Training log file. Can be passed multiple times.")
    parser.add_argument("--config", action="append", default=[], help="Config file. Can be passed multiple times.")
    parser.add_argument("--code", action="append", default=[], help="Relevant code file. Can be passed multiple times.")
    parser.add_argument("--notes", help="Optional free-form notes file.")
    parser.add_argument("--outdir", required=True, help="Output case bundle directory.")
    parser.add_argument("--log-tail-lines", type=int, default=120, help="How many trailing lines of each log to embed.")
    parser.add_argument("--config-lines", type=int, default=160, help="How many leading lines of each config to embed.")
    parser.add_argument("--code-lines", type=int, default=200, help="How many leading lines of each code file to embed.")
    args = parser.parse_args()

    outdir = Path(args.outdir).expanduser().resolve()
    files_dir = outdir / "files"
    outdir.mkdir(parents=True, exist_ok=True)
    files_dir.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, object] = {
        "goal": args.goal,
        "files": {"logs": [], "configs": [], "code": [], "notes": None},
    }
    copied_paths: dict[str, Path] = {}
    excerpts: dict[str, str] = {}

    for category, paths, preview_lines, preview_mode in [
        ("logs", args.log, args.log_tail_lines, "tail"),
        ("configs", args.config, args.config_lines, "head"),
        ("code", args.code, args.code_lines, "head"),
    ]:
        for raw_path in paths:
            src = Path(raw_path).expanduser().resolve()
            if not src.exists():
                raise FileNotFoundError(f"{category[:-1]} file not found: {src}")
            copied = copy_into_bundle(src, files_dir)
            manifest["files"][category].append(str(copied.relative_to(outdir)))
            copied_paths[f"{category[:-1]}:{src.name}"] = copied
            text = read_text(src)
            lines = text.splitlines()
            if preview_mode == "tail" and len(lines) > preview_lines:
                preview = "\n".join(lines[-preview_lines:])
            elif preview_mode == "head" and len(lines) > preview_lines:
                preview = "\n".join(lines[:preview_lines])
            else:
                preview = text
            excerpts[f"{category[:-1]}:{src.name}"] = preview

    notes_text = ""
    if args.notes:
        notes_src = Path(args.notes).expanduser().resolve()
        if not notes_src.exists():
            raise FileNotFoundError(f"notes file not found: {notes_src}")
        copied = copy_into_bundle(notes_src, files_dir)
        manifest["files"]["notes"] = str(copied.relative_to(outdir))
        copied_paths[f"notes:{notes_src.name}"] = copied
        notes_text = read_text(notes_src)

    case_md = render_case_md(args.goal, notes_text, copied_paths, excerpts)
    (outdir / "CASE.md").write_text(case_md, encoding="utf-8")
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Wrote case bundle to {outdir}")
    print(f"- {(outdir / 'CASE.md')}")
    print(f"- {(outdir / 'manifest.json')}")
    print(f"- {files_dir}")


if __name__ == "__main__":
    main()

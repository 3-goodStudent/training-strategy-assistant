from __future__ import annotations

import json
import shutil
from pathlib import Path


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def preview_text(text: str, mode: str, max_lines: int) -> str:
    lines = text.splitlines()
    if len(lines) <= max_lines:
        return text
    if mode == "tail":
        return "\n".join(lines[-max_lines:])
    return "\n".join(lines[:max_lines])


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


def build_case_bundle(
    *,
    goal: str,
    logs: list[str],
    configs: list[str],
    code: list[str],
    notes: str | None,
    outdir: str,
    log_tail_lines: int,
    config_lines: int,
    code_lines: int,
) -> dict[str, str]:
    outdir_path = Path(outdir).expanduser().resolve()
    files_dir = outdir_path / "files"
    outdir_path.mkdir(parents=True, exist_ok=True)
    files_dir.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, object] = {
        "goal": goal,
        "files": {"logs": [], "configs": [], "code": [], "notes": None},
    }
    copied_paths: dict[str, Path] = {}
    excerpts: dict[str, str] = {}

    for category, paths, preview_lines, preview_mode in [
        ("logs", logs, log_tail_lines, "tail"),
        ("configs", configs, config_lines, "head"),
        ("code", code, code_lines, "head"),
    ]:
        for raw_path in paths:
            src = Path(raw_path).expanduser().resolve()
            if not src.exists():
                raise FileNotFoundError(f"{category[:-1]} file not found: {src}")
            copied = copy_into_bundle(src, files_dir)
            manifest["files"][category].append(str(copied.relative_to(outdir_path)))
            copied_paths[f"{category[:-1]}:{src.name}"] = copied
            text = read_text(src)
            excerpts[f"{category[:-1]}:{src.name}"] = preview_text(text, preview_mode, preview_lines)

    notes_text = ""
    if notes:
        notes_src = Path(notes).expanduser().resolve()
        if not notes_src.exists():
            raise FileNotFoundError(f"notes file not found: {notes_src}")
        copied = copy_into_bundle(notes_src, files_dir)
        manifest["files"]["notes"] = str(copied.relative_to(outdir_path))
        copied_paths[f"notes:{notes_src.name}"] = copied
        notes_text = read_text(notes_src)

    case_md = render_case_md(goal, notes_text, copied_paths, excerpts)
    case_path = outdir_path / "CASE.md"
    manifest_path = outdir_path / "manifest.json"
    case_path.write_text(case_md, encoding="utf-8")
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return {
        "outdir": str(outdir_path),
        "case_md": str(case_path),
        "manifest": str(manifest_path),
        "files_dir": str(files_dir),
    }


def load_manifest(case_dir: str) -> tuple[Path, dict]:
    case_dir_path = Path(case_dir).expanduser().resolve()
    manifest_path = case_dir_path / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"manifest.json not found in {case_dir_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return case_dir_path, manifest


def render_prompt(case_dir: str, program_path: str = "program.md") -> str:
    case_dir_path = Path(case_dir).expanduser().resolve()
    case_md_path = case_dir_path / "CASE.md"
    if not case_md_path.exists():
        raise FileNotFoundError(f"CASE.md not found in {case_dir_path}")
    return (
        f"Read `{program_path}` and `{case_md_path}`. "
        "Diagnose the main training issue, propose at most 3 targeted experiments, "
        "define the success criterion for each, and recommend what to keep or discard."
    )

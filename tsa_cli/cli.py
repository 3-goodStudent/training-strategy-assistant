from __future__ import annotations

import argparse
from pathlib import Path

from tsa_cli.case_bundle import build_case_bundle, load_manifest, render_prompt


def cmd_init_case(args: argparse.Namespace) -> int:
    result = build_case_bundle(
        goal=args.goal,
        logs=args.log,
        configs=args.config,
        code=args.code,
        notes=args.notes,
        outdir=args.outdir,
        log_tail_lines=args.log_tail_lines,
        config_lines=args.config_lines,
        code_lines=args.code_lines,
    )
    print(f"Wrote case bundle to {result['outdir']}")
    print(f"- {result['case_md']}")
    print(f"- {result['manifest']}")
    print(f"- {result['files_dir']}")
    return 0


def cmd_inspect_case(args: argparse.Namespace) -> int:
    case_dir, manifest = load_manifest(args.case_dir)
    print(f"Case directory: {case_dir}")
    print(f"Goal: {manifest.get('goal', '')}")
    files = manifest.get("files", {})
    for key in ("logs", "configs", "code"):
        items = files.get(key, [])
        print(f"{key}: {len(items)}")
        for item in items:
            print(f"  - {item}")
    notes = files.get("notes")
    print(f"notes: {notes if notes else 'none'}")
    case_md = case_dir / "CASE.md"
    print(f"case_md: {case_md}")
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    print(render_prompt(args.case_dir, args.program))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tsa", description="Training Strategy Assistant CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_case = subparsers.add_parser("init-case", help="Build a case bundle from logs, configs, and code.")
    init_case.add_argument("--goal", required=True, help="Concrete optimization goal for this case.")
    init_case.add_argument("--log", action="append", default=[], help="Training log file. Can be passed multiple times.")
    init_case.add_argument("--config", action="append", default=[], help="Config file. Can be passed multiple times.")
    init_case.add_argument("--code", action="append", default=[], help="Relevant code file. Can be passed multiple times.")
    init_case.add_argument("--notes", help="Optional free-form notes file.")
    init_case.add_argument("--outdir", required=True, help="Output case bundle directory.")
    init_case.add_argument("--log-tail-lines", type=int, default=120, help="How many trailing lines of each log to embed.")
    init_case.add_argument("--config-lines", type=int, default=160, help="How many leading lines of each config to embed.")
    init_case.add_argument("--code-lines", type=int, default=200, help="How many leading lines of each code file to embed.")
    init_case.set_defaults(func=cmd_init_case)

    inspect_case = subparsers.add_parser("inspect-case", help="Print a short summary of an existing case bundle.")
    inspect_case.add_argument("case_dir", help="Case bundle directory containing manifest.json.")
    inspect_case.set_defaults(func=cmd_inspect_case)

    prompt = subparsers.add_parser("prompt", help="Print a ready-to-paste prompt for an existing case bundle.")
    prompt.add_argument("case_dir", help="Case bundle directory containing CASE.md.")
    prompt.add_argument("--program", default="program.md", help="Path to the assistant operating guide to mention in the prompt.")
    prompt.set_defaults(func=cmd_prompt)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

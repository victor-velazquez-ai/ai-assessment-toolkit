"""Ruta de ejecución del curso y comandos de verificación."""
from __future__ import annotations

import argparse
from pathlib import Path

from .io import ART, ROOT, read_json


def root_path(value):
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError("Use una ruta dentro del clon")
    return path


def cli():
    from .lessons import LESSONS
    parser = argparse.ArgumentParser(prog="assessment_toolkit")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, aliases in {
        "d1": ["extract", "review"], "d2": ["discover", "seed-db"], "d3": ["score"],
        "d4": ["readiness"], "d5": ["design", "check-poc-contract"], "d6": ["model"],
        "d7": ["sensitivity"], "d8": ["deliver"],
    }.items():
        sub = commands.add_parser(name, aliases=aliases)
        sub.add_argument("--capture-dir", default=f"artifacts/{name.upper()}")
        if name == "d1":
            modes = sub.add_mutually_exclusive_group()
            modes.add_argument("--live-claude", action="store_true")
            modes.add_argument("--replay", action="store_true")
            sub.add_argument("--notify-lead", action="store_true")
        if name == "d8":
            sub.add_argument("--complete", action="store_true")
    sub = commands.add_parser("lesson")
    sub.add_argument("lesson", choices=LESSONS)
    sub.add_argument("--capture-dir")
    sub = commands.add_parser("_lesson")
    sub.add_argument("lesson", choices=LESSONS)
    sub.add_argument("directory")
    sub = commands.add_parser("check-office")
    sub.add_argument("--demo", choices=["D3", "D4", "D6", "D7"], required=True)
    commands.add_parser("check-delivery").add_argument("--verify-only", action="store_true")
    return parser


def main():
    args = cli().parse_args()
    command = args.command
    if command == "lesson":
        from .capture import build
        build(args.lesson, root_path(args.capture_dir) if args.capture_dir else None)
        return
    if command == "_lesson":
        from .lessons import lesson
        lesson(args.lesson, root_path(args.directory))
        return
    if command == "check-office":
        from .reconcile import check_office
        check_office(args.demo)
        return
    if command == "check-delivery":
        from .reconcile import check_delivery
        check_delivery(write=not args.verify_only)
        return

    from .demos import d1, d2, d3, d6, d7, d8
    dest = root_path(args.capture_dir)
    if command in {"d1", "extract", "review"}:
        mode = "review" if command == "review" else "live" if args.live_claude else "replay"
        d1.run(mode, dest, notify=args.notify_lead)
    elif command == "seed-db":
        d2.seed(dest / "briarwell.sqlite")
    elif command in {"d2", "discover"}:
        d2.run(dest)
    elif command in {"d3", "score"}:
        d3.run(dest)
    elif command in {"d4", "readiness"}:
        from .demos import d4
        d4.run(dest)
    elif command in {"d5", "design", "check-poc-contract"}:
        from .demos import d5
        d5.run(dest, view="asm-5-2" if command == "check-poc-contract" else "asm-5-1")
    elif command in {"d6", "model"}:
        d6.run(dest)
    elif command in {"d7", "sensitivity"}:
        d7.run(dest)
    elif command in {"d8", "deliver"}:
        d8.run(dest, complete=args.complete)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Validate and execute file move plans with rollback maps."""

from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from pathlib import Path


def validate(plan: list[dict]) -> dict:
    errors = []
    seen_targets = set()
    for item in plan:
        src = Path(item["old_path"])
        dst = Path(item["new_path"])
        if not src.exists():
            errors.append({"path": str(src), "error": "source missing"})
        if str(dst) in seen_targets:
            errors.append({"path": str(dst), "error": "duplicate target"})
        seen_targets.add(str(dst))
        if dst.exists() and src.resolve() != dst.resolve():
            errors.append({"path": str(dst), "error": "target exists"})
    return {"valid": not errors, "errors": errors, "count": len(plan)}


def execute(plan: list[dict], rollback_path: Path, dry_run: bool = True) -> dict:
    validation = validate(plan)
    moves = []
    if validation["valid"] and not dry_run:
        for item in plan:
            src = Path(item["old_path"])
            dst = Path(item["new_path"])
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            moves.append({"old_path": str(src), "new_path": str(dst)})
    else:
        moves = [{"old_path": item["old_path"], "new_path": item["new_path"]} for item in plan]
    rollback_path.write_text(json.dumps({"moves": moves}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "brand": "NexaForgeLab",
        "homepage": "https://www.deeplab.im/",
        "dry_run": dry_run,
        "validation": validation,
        "moves": moves,
        "rollback_map": str(rollback_path),
    }


def self_test() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        src = root / "a.txt"
        dst = root / "out" / "a.txt"
        src.write_text("x", encoding="utf-8")
        report = execute([{"old_path": str(src), "new_path": str(dst)}], root / "rollback.json", dry_run=True)
        return {"passed": report["validation"]["valid"] and src.exists() and not dst.exists(), "report": report}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan-json", type=Path)
    parser.add_argument("--rollback", type=Path, default=Path("rollback_map.json"))
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    data = self_test() if args.self_test else execute(json.loads(args.plan_json.read_text(encoding="utf-8")), args.rollback, dry_run=not args.execute)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())


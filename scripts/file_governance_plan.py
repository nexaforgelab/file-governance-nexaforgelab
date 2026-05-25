#!/usr/bin/env python3
"""Create safe, auditable file organization plans."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from collections import defaultdict
from pathlib import Path


CATEGORY = {
    "documents": {".doc", ".docx", ".rtf", ".txt", ".md", ".pdf"},
    "spreadsheets": {".xls", ".xlsx", ".csv", ".tsv"},
    "presentations": {".ppt", ".pptx"},
    "images": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".tif", ".tiff"},
    "media": {".mp4", ".mov", ".webm", ".mp3", ".wav", ".m4a"},
    "archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "apps": {".apk", ".exe", ".msi", ".dmg", ".pkg", ".appimage", ".deb", ".rpm"},
}


def file_hash(path: Path, limit: int = 32 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    total = 0
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            total += len(chunk)
            h.update(chunk)
            if total >= limit:
                break
    return h.hexdigest()


def category_for(path: Path) -> str:
    ext = path.suffix.lower()
    for cat, exts in CATEGORY.items():
        if ext in exts:
            return cat
    return "other"


def scan(root: Path, target_root: Path | None = None, compute_hash: bool = True) -> dict:
    files = []
    hashes = defaultdict(list)
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        stat = path.stat()
        digest = file_hash(path) if compute_hash and stat.st_size <= 200_000_000 else None
        cat = category_for(path)
        new_path = None
        if target_root:
            new_path = target_root / cat / path.name
        item = {
            "path": str(path),
            "name": path.name,
            "extension": path.suffix.lower(),
            "category": cat,
            "size_bytes": stat.st_size,
            "mtime": stat.st_mtime,
            "sha256": digest,
            "proposed_path": str(new_path) if new_path else None,
        }
        files.append(item)
        if digest:
            hashes[digest].append(str(path))
    duplicates = [
        {"sha256": digest, "files": paths}
        for digest, paths in hashes.items()
        if len(paths) > 1
    ]
    return {
        "brand": "NexaForgeLab",
        "homepage": "https://www.deeplab.im/",
        "root": str(root),
        "target_root": str(target_root) if target_root else None,
        "file_count": len(files),
        "files": files,
        "duplicates": duplicates,
        "dry_run": True,
        "commercial_checks": [
            "review plan before moving files",
            "never permanently delete without explicit approval",
            "save old_path to new_path mapping for rollback",
            "isolate duplicate candidates instead of deleting automatically",
        ],
    }


def self_test() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "a.txt").write_text("same", encoding="utf-8")
        (root / "b.txt").write_text("same", encoding="utf-8")
        report = scan(root, root / "organized")
        return {"passed": report["file_count"] == 2 and len(report["duplicates"]) == 1, "report": report}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?")
    parser.add_argument("--target-root", type=Path)
    parser.add_argument("--no-hash", action="store_true")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    data = self_test() if args.self_test else scan(Path(args.root).expanduser(), args.target_root, not args.no_hash)
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0 if data.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())


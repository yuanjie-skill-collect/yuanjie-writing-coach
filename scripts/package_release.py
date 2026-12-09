#!/usr/bin/env python3
"""Build a deterministic release ZIP using an explicit allowlist."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
import zipfile
from pathlib import Path


ROOT_FILES = {
    "SKILL.md",
    "README.md",
    "RIGHTS.md",
    "THIRD-PARTY-NOTICES.md",
    "VERSION",
    "CHANGELOG.md",
    "LICENSE",
    "LICENSE-DOCS",
}
INCLUDE_DIRS = {"agents", "assets", "references", "docs", "scripts"}
EXCLUDED_PARTS = {"__pycache__", ".git", ".github", "tests", "dist"}


def load_validator(root: Path):
    path = root / "scripts" / "validate_skill.py"
    spec = importlib.util.spec_from_file_location("validate_skill", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load validate_skill.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def collect_files(root: Path) -> list[Path]:
    files = [root / name for name in ROOT_FILES]
    for directory in INCLUDE_DIRS:
        for path in (root / directory).rglob("*"):
            if path.is_file() and not (set(path.relative_to(root).parts) & EXCLUDED_PARTS):
                files.append(path)
    missing = [path for path in files if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing release files: {missing}")
    return sorted(files, key=lambda path: path.relative_to(root).as_posix())


def build(root: Path, output_dir: Path, tag: str | None = None) -> tuple[Path, Path]:
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    expected_tag = tag or f"v{version}"
    validator = load_validator(root)
    errors = validator.validate(root, expected_tag)
    if errors:
        raise RuntimeError("Validation failed:\n" + "\n".join(f"- {item}" for item in errors))

    output_dir.mkdir(parents=True, exist_ok=True)
    archive_name = f"yuanjie-writing-coach-v{version}.zip"
    archive_path = output_dir / archive_name
    checksum_path = output_dir / f"{archive_name}.sha256"
    fixed_time = (2020, 1, 1, 0, 0, 0)

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in collect_files(root):
            relative = path.relative_to(root).as_posix()
            info = zipfile.ZipInfo(f"yuanjie-writing-coach/{relative}", fixed_time)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())

    digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    checksum_path.write_text(f"{digest}  {archive_name}\n", encoding="ascii")
    return archive_path, checksum_path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("dist"))
    parser.add_argument("--tag")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    archive, checksum = build(root, args.output_dir.resolve(), args.tag)
    print(archive)
    print(checksum)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

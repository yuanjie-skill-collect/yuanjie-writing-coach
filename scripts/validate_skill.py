#!/usr/bin/env python3
"""Validate the repository structure and public-safety invariants."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


REQUIRED_FILES = [
    "SKILL.md",
    "README.md",
    "RIGHTS.md",
    "THIRD-PARTY-NOTICES.md",
    "VERSION",
    "CHANGELOG.md",
    "LICENSE",
    "LICENSE-DOCS",
    "agents/openai.yaml",
    "assets/yuanjie-wechat-official-account.jpg",
    "references/prompt-library.md",
    "references/writing-methods.md",
    "references/source-map.md",
    "docs/maintenance.md",
    "docs/privacy.md",
    "docs/acceptance-tests.md",
    "scripts/upgrade_skill.py",
]

TEXT_SUFFIXES = {".md", ".py", ".yml", ".yaml", ".txt", ".toml"}
PROMPT_ID_RE = re.compile(r"^### ([a-z0-9][a-z0-9-]*)$", re.MULTILINE)
PROMPT_TYPE_RE = re.compile(r"^- Type: `(source|adapted|new)`$", re.MULTILINE)
SOURCE_ID_RE = re.compile(r"\bSRC-[A-Z0-9-]+\b")
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
AT_NAME_RE = re.compile(r"@[\u4e00-\u9fff]{2,6}")

PRIVATE_PATTERNS = {
    "private Feishu wiki URL": re.compile(r"https?://[^\s)]*feishu\.cn/wiki/", re.I),
    "Tencent meeting URL": re.compile(r"https?://[^\s)]*meeting\.tencent\.com/", re.I),
    "Feishu form URL": re.compile(r"https?://[^\s)]*feishu\.cn/share/base/form", re.I),
    "questionnaire token": re.compile(r"\bshrcn[a-z0-9]{10,}\b", re.I),
    "access password field": re.compile(r"访问密码\s*[:：]\s*\S+", re.I),
}

ALLOWED_NAME_MARKERS = {
    "园姐",
    "yuanjie-skill-collect",
    "Yuanjie Skill Maintainers",
    "test@example.invalid",
}
SAFE_TEST_FIXTURES = {
    "https://my.feishu.cn/wiki/private-example",
}


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _parse_frontmatter(text: str) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    if not text.startswith("---\n"):
        return {}, ["SKILL.md must start with YAML frontmatter"]
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, ["SKILL.md frontmatter is not closed"]
    values: dict[str, str] = {}
    for raw_line in text[4:end].splitlines():
        if ":" not in raw_line:
            errors.append(f"Invalid frontmatter line: {raw_line!r}")
            continue
        key, value = raw_line.split(":", 1)
        values[key.strip()] = value.strip().strip('"')
    return values, errors


def _jpeg_has_exif(path: Path) -> bool:
    data = path.read_bytes()
    if not data.startswith(b"\xff\xd8"):
        return False
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            offset += 1
            continue
        marker = data[offset + 1]
        if marker in {0xD8, 0xD9}:
            offset += 2
            continue
        if offset + 4 > len(data):
            break
        size = int.from_bytes(data[offset + 2 : offset + 4], "big")
        if size < 2:
            break
        segment = data[offset + 4 : offset + 2 + size]
        if marker == 0xE1 and segment.startswith(b"Exif\x00\x00"):
            return True
        offset += 2 + size
    return False


def _validate_prompt_library(root: Path, errors: list[str]) -> tuple[int, set[str]]:
    path = root / "references" / "prompt-library.md"
    text = _read(path)
    matches = list(PROMPT_ID_RE.finditer(text))
    if not matches:
        errors.append("prompt-library.md contains no prompt entries")
        return 0, set()

    ids: set[str] = set()
    for index, match in enumerate(matches):
        prompt_id = match.group(1)
        if prompt_id in ids:
            errors.append(f"Duplicate prompt ID: {prompt_id}")
        ids.add(prompt_id)
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[match.end() : end]
        type_match = PROMPT_TYPE_RE.search(block)
        if not type_match:
            errors.append(f"{prompt_id} is missing a valid Type label")
        if "- Source:" not in block:
            errors.append(f"{prompt_id} is missing a Source line")
        if "```text" not in block:
            errors.append(f"{prompt_id} is missing a copyable prompt block")
    return len(matches), ids


def validate(root: Path, tag: str | None = None) -> list[str]:
    errors: list[str] = []

    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            errors.append(f"Missing required file: {relative}")
    if errors:
        return errors

    version = _read(root / "VERSION").strip()
    if not SEMVER_RE.fullmatch(version):
        errors.append(f"VERSION is not semantic versioning: {version!r}")
    if tag and tag != f"v{version}":
        errors.append(f"Tag {tag!r} does not match VERSION v{version}")
    changelog = _read(root / "CHANGELOG.md")
    if f"## [{version}]" not in changelog:
        errors.append(f"CHANGELOG.md has no section for {version}")

    skill_text = _read(root / "SKILL.md")
    frontmatter, fm_errors = _parse_frontmatter(skill_text)
    errors.extend(fm_errors)
    if frontmatter.get("name") != root.name:
        errors.append(
            f"Skill name {frontmatter.get('name')!r} does not match directory {root.name!r}"
        )
    if len(frontmatter.get("description", "")) < 60:
        errors.append("Skill description is missing or too short")
    if "allow_implicit_invocation: true" not in _read(root / "agents" / "openai.yaml"):
        errors.append("agents/openai.yaml must keep implicit invocation enabled")

    prompt_count, prompt_ids = _validate_prompt_library(root, errors)
    source_text = _read(root / "references" / "source-map.md")
    source_ids = set(SOURCE_ID_RE.findall(source_text))
    if not source_ids:
        errors.append("source-map.md contains no stable source IDs")
    prompt_text = _read(root / "references" / "prompt-library.md")
    for referenced in set(SOURCE_ID_RE.findall(prompt_text)):
        if referenced not in source_ids:
            errors.append(f"Prompt library references unknown source ID: {referenced}")

    index_text = prompt_text.split("## Find a Starting Point", 1)[0]
    indexed_ids = set(re.findall(r"`([a-z0-9][a-z0-9-]*)`", index_text))
    if indexed_ids != prompt_ids:
        missing = sorted(prompt_ids - indexed_ids)
        extra = sorted(indexed_ids - prompt_ids)
        if missing:
            errors.append(f"Prompt index is missing IDs: {', '.join(missing)}")
        if extra:
            errors.append(f"Prompt index contains unknown IDs: {', '.join(extra)}")

    image = root / "assets" / "yuanjie-wechat-official-account.jpg"
    if _jpeg_has_exif(image):
        errors.append("WeChat QR image still contains EXIF metadata")
    if image.stat().st_size < 10_000:
        errors.append("WeChat QR image is suspiciously small")

    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(root)
        if relative.as_posix() == "scripts/validate_skill.py":
            continue
        text = _read(path)
        scan_text = text
        if "tests" in relative.parts:
            for fixture in SAFE_TEST_FIXTURES:
                scan_text = scan_text.replace(fixture, "<SAFE_TEST_FIXTURE>")
        for label, pattern in PRIVATE_PATTERNS.items():
            if pattern.search(scan_text):
                errors.append(f"{relative}: contains forbidden {label}")
        if AT_NAME_RE.search(scan_text):
            errors.append(f"{relative}: contains a possible @-mention of a person")
        for email in EMAIL_RE.findall(scan_text):
            if email not in ALLOWED_NAME_MARKERS and "noreply" not in email.lower():
                errors.append(f"{relative}: contains non-allowlisted email {email}")

    if prompt_count < 8:
        errors.append(f"Expected at least 8 prompts, found {prompt_count}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=Path(__file__).resolve().parents[1])
    parser.add_argument("--tag", help="Expected release tag, for example v0.1.0")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    errors = validate(root, args.tag)
    if errors:
        print("Validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Validation passed: {root.name} v{(root / 'VERSION').read_text().strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

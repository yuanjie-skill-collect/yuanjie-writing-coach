#!/usr/bin/env python3
"""检查或应用 Git 安装版 Skill 的安全更新。"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Iterable


REPO_URL = "https://github.com/yuanjie-skill-collect/yuanjie-writing-coach.git"
RELEASES_API = (
    "https://api.github.com/repos/yuanjie-skill-collect/"
    "yuanjie-writing-coach/releases?per_page=100"
)
SEMVER_TAG_RE = re.compile(r"^v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


class UpgradeError(RuntimeError):
    pass


def semver(tag: str) -> tuple[int, int, int] | None:
    match = SEMVER_TAG_RE.fullmatch(tag)
    return tuple(int(part) for part in match.groups()) if match else None


def select_latest_release(releases: Iterable[dict]) -> dict:
    eligible = []
    for release in releases:
        tag = str(release.get("tag_name", ""))
        version = semver(tag)
        if (
            version
            and release.get("draft") is False
            and release.get("prerelease") is False
            and release.get("published_at") is not None
        ):
            eligible.append((version, tag, release))
    if not eligible:
        raise UpgradeError("目前没有可用的稳定语义化版本 GitHub Release")
    eligible.sort(key=lambda item: item[0])
    return eligible[-1][2]


def _git(root: Path, *args: str, check: bool = True) -> str:
    process = subprocess.run(
        ["git", "-C", str(root), *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if check and process.returncode:
        raise UpgradeError(process.stderr.strip() or f"git {' '.join(args)} 执行失败")
    return process.stdout.strip()


def _remote_url(root: Path) -> str:
    url = _git(root, "remote", "get-url", "origin")
    return url.removesuffix(".git")


def require_safe_git_install(root: Path, expected_remote: str = REPO_URL) -> None:
    if not (root / ".git").exists():
        raise UpgradeError(
            "当前是 ZIP 安装。请下载最新 Release ZIP，不要自动覆盖现有目录。"
        )
    expected = expected_remote.removesuffix(".git")
    if _remote_url(root) != expected:
        raise UpgradeError("origin 未指向受支持的仓库")
    dirty = _git(root, "status", "--porcelain")
    if dirty:
        raise UpgradeError("安装目录存在本地修改，已停止更新")


def installed_version(root: Path) -> str:
    return (root / "VERSION").read_text(encoding="utf-8").strip()


def fetch_releases() -> list[dict]:
    request = urllib.request.Request(
        RELEASES_API,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "yuanjie-writing-coach"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def verify_remote_tag(root: Path, tag: str) -> None:
    output = _git(root, "ls-remote", "--tags", "origin", f"refs/tags/{tag}")
    if not output:
        raise UpgradeError(f"远端标签 {tag} 不存在")


def run_validator(root: Path, tag: str) -> None:
    process = subprocess.run(
        [sys.executable, str(root / "scripts" / "validate_skill.py"), "--tag", tag],
        cwd=root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if process.returncode:
        raise UpgradeError(process.stdout.strip() or "校验失败")


def apply_update(
    root: Path,
    latest_tag: str,
    validator: Callable[[Path, str], None] = run_validator,
    expected_remote: str = REPO_URL,
) -> None:
    require_safe_git_install(root, expected_remote)
    verify_remote_tag(root, latest_tag)
    old_head = _git(root, "rev-parse", "HEAD")
    _git(root, "fetch", "--no-tags", "origin", f"refs/tags/{latest_tag}:refs/tags/{latest_tag}")
    target = _git(root, "rev-parse", f"{latest_tag}^{{commit}}")
    switched = False
    try:
        _git(root, "switch", "--detach", target)
        switched = True
        validator(root, latest_tag)
    except Exception:
        if switched:
            _git(root, "switch", "--detach", old_head, check=False)
        raise


def check(root: Path) -> None:
    current = installed_version(root)
    try:
        require_safe_git_install(root)
    except UpgradeError as error:
        print(f"已安装版本：v{current}")
        print(str(error))
        return
    release = select_latest_release(fetch_releases())
    tag = str(release["tag_name"])
    verify_remote_tag(root, tag)
    latest = semver(tag)
    current_version = tuple(int(part) for part in current.split("."))
    status = "有可用更新" if latest and latest > current_version else "已是最新版本"
    print(f"已安装版本：v{current}")
    print(f"最新稳定 Release：{tag}")
    print(f"状态：{status}")


def main() -> int:
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        if args.check:
            check(root)
            return 0
        require_safe_git_install(root)
        release = select_latest_release(fetch_releases())
        tag = str(release["tag_name"])
        apply_update(root, tag)
        print(f"已更新到 {tag}。请新开一个 Codex 会话，让 Skill 重新加载。")
        return 0
    except (UpgradeError, OSError, urllib.error.URLError) as error:
        print(f"升级已停止：{error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

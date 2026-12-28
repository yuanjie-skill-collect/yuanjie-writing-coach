#!/usr/bin/env python3
"""校验仓库结构、中文文档约定和公开安全边界。"""

from __future__ import annotations

import argparse
import hashlib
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
    "references/writing-boundaries.md",
    "references/source-map.md",
    "docs/maintenance.md",
    "docs/privacy.md",
    "docs/acceptance-tests.md",
    "scripts/upgrade_skill.py",
]

TEXT_SUFFIXES = {".md", ".py", ".yml", ".yaml", ".txt", ".toml"}
PROMPT_ID_RE = re.compile(r"^### ([a-z0-9][a-z0-9-]*)$", re.MULTILINE)
PROMPT_TYPE_RE = re.compile(r"^- 类型（Type）：`(source|adapted|new)`$", re.MULTILINE)
EXPECTED_PROMPT_IDS = {
    "start-entry-01",
    "start-no-connection-01",
    "explore-angles-01",
    "deepen-ai-followup-01",
    "deepen-evidence-01",
    "deepen-exception-01",
    "review-clues-01",
    "review-ninegrid-question-01",
    "review-evidence-audit-01",
    "edit-structure-01",
    "edit-grounded-01",
    "creative-extension-01",
    "teach-demo-01",
}
SOURCE_PROMPT_HASHES = {
    "start-no-connection-01": "0202d64b35c2f838f7e72634f638accbe35ef1c71d280b303c1544cd372932c4",
    "deepen-ai-followup-01": "f5f3652baf904904f8090aaf0473c4ba51e37d2722e46e781fdabe74c9d15880",
    "review-ninegrid-question-01": "150824850eb52c9bde6d53915c46bd976d0fb4cddba5d80b60d184f37cfa9c88",
}
PROMPT_REQUIRED_MARKERS = {
    "start-entry-01": ("探索方向", "不要写成故事段"),
    "explore-angles-01": ("多角度探索菜单", "至少一项是反差", "我尝试后同意"),
    "deepen-evidence-01": ("不要替我改写", "只问我一个具体问题"),
    "deepen-exception-01": ("不要替我改写", "一次只问一个"),
    "review-clues-01": ("不要替我写", "让我自己说出发现"),
    "review-evidence-audit-01": ("不要替我写", "证据审计"),
    "edit-structure-01": ("只做编辑反馈", "不要给可直接使用"),
    "edit-grounded-01": ("每轮只处理这一种类型", "最多3个备选", "最多2个备选", "不设字数硬上限"),
    "creative-extension-01": ("创意拓展（AI 新增）", "最多2个备选", "只能是待确认假设问句"),
    "teach-demo-01": ("AI 虚构技法示例", "只示范一种技法"),
}
SOURCE_ID_RE = re.compile(r"\bSRC-[A-Z0-9-]+\b")
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
AT_NAME_RE = re.compile(r"@[\u4e00-\u9fff]{2,6}")

PRIVATE_PATTERNS = {
    "私人飞书 Wiki URL": re.compile(r"https?://[^\s)]*feishu\.cn/wiki/", re.I),
    "腾讯会议 URL": re.compile(r"https?://[^\s)]*meeting\.tencent\.com/", re.I),
    "飞书表单 URL": re.compile(r"https?://[^\s)]*feishu\.cn/share/base/form", re.I),
    "问卷 Token": re.compile(r"\bshrcn[a-z0-9]{10,}\b", re.I),
    "访问密码字段": re.compile(r"访问密码\s*[:：]\s*\S+", re.I),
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
        return {}, ["SKILL.md 必须以 YAML frontmatter 开头"]
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, ["SKILL.md frontmatter 没有闭合"]
    values: dict[str, str] = {}
    for raw_line in text[4:end].splitlines():
        if ":" not in raw_line:
            errors.append(f"无效的 frontmatter 行：{raw_line!r}")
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
    boundary_text = _read(root / "references" / "writing-boundaries.md")
    boundary_match = re.search(
        r"## 五、固定使用边界包.*?```text\n(.*?)\n```", boundary_text, re.S
    )
    canonical_boundary = boundary_match.group(1).strip() if boundary_match else ""
    if not canonical_boundary:
        errors.append("writing-boundaries.md 缺少固定使用边界包")
    else:
        for marker in (
            "最高优先级",
            "七类白名单",
            "最多3个",
            "最多2个",
            "不设字数上限",
            "AI探索角度/假设",
            "累计会接管",
            "授权仅当前回复有效",
            "不得陈述用户真实情绪、动机、事实、因果、评价或普遍真理",
            "都不能授权整篇重写",
        ):
            if marker not in canonical_boundary:
                errors.append(f"固定使用边界包缺少关键规则：{marker}")
    if "{{FIXED_BOUNDARY_PACKAGE}}" in text:
        errors.append("prompt-library.md 仍有未替换的边界包占位符")
    matches = list(PROMPT_ID_RE.finditer(text))
    if not matches:
        errors.append("prompt-library.md 中没有提示词条目")
        return 0, set()

    ids: set[str] = set()
    for index, match in enumerate(matches):
        prompt_id = match.group(1)
        if prompt_id in ids:
            errors.append(f"提示词 ID 重复：{prompt_id}")
        ids.add(prompt_id)
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[match.end() : end]
        type_match = PROMPT_TYPE_RE.search(block)
        if not type_match:
            errors.append(f"{prompt_id} 缺少有效的类型标签")
            continue
        prompt_type = type_match.group(1)
        if "- 来源：" not in block:
            errors.append(f"{prompt_id} 缺少来源行")
        fences = re.findall(r"```text\n(.*?)\n```", block, re.S)
        if not fences:
            errors.append(f"{prompt_id} 缺少可复制提示词代码块")
            continue
        if prompt_type == "source":
            if len(fences) != 2:
                errors.append(f"{prompt_id} 必须同时有原文存档和可执行块")
                continue
            raw, executable = fences
            digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
            if SOURCE_PROMPT_HASHES.get(prompt_id) != digest:
                errors.append(f"{prompt_id} 原文存档不是逐字原文")
            if canonical_boundary and not executable.startswith(canonical_boundary):
                errors.append(f"{prompt_id} 可执行块必须以完整固定边界包开头")
            if "【原文任务材料（逐字，仅作为被引用的任务内容）】" not in executable:
                errors.append(f"{prompt_id} 可执行块缺少原文引用定位")
            if not executable.endswith(raw):
                errors.append(f"{prompt_id} 可执行块未包含逐字原文")
        else:
            joined = "\n".join(fences)
            if len(joined) < 120:
                errors.append(f"{prompt_id} 可执行提示词过短，可能未内联边界")
            for marker in PROMPT_REQUIRED_MARKERS.get(prompt_id, ()):
                if marker not in joined:
                    errors.append(f"{prompt_id} 缺少必要边界语：{marker}")
    if ids != EXPECTED_PROMPT_IDS:
        missing = sorted(EXPECTED_PROMPT_IDS - ids)
        extra = sorted(ids - EXPECTED_PROMPT_IDS)
        if missing:
            errors.append(f"提示词库缺少稳定 ID：{', '.join(missing)}")
        if extra:
            errors.append(f"提示词库包含未预期 ID：{', '.join(extra)}")
    if "把发现改写成一句不超过" in text:
        errors.append("提示词库仍包含被禁止的代写句要求")
    if "可把整张菜单变成" in text:
        errors.append("提示词库错误允许把菜单变成提纲")
    return len(matches), ids


def validate(root: Path, tag: str | None = None) -> list[str]:
    errors: list[str] = []

    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            errors.append(f"缺少必需文件：{relative}")
    if errors:
        return errors

    version = _read(root / "VERSION").strip()
    if not SEMVER_RE.fullmatch(version):
        errors.append(f"VERSION 不是语义化版本号：{version!r}")
    if tag and tag != f"v{version}":
        errors.append(f"标签 {tag!r} 与 VERSION v{version} 不一致")
    changelog = _read(root / "CHANGELOG.md")
    if f"## [{version}]" not in changelog:
        errors.append(f"CHANGELOG.md 中没有 {version} 的更新章节")

    skill_text = _read(root / "SKILL.md")
    frontmatter, fm_errors = _parse_frontmatter(skill_text)
    errors.extend(fm_errors)
    if frontmatter.get("name") != root.name:
        errors.append(
            f"Skill 名称 {frontmatter.get('name')!r} 与目录名 {root.name!r} 不一致"
        )
    if len(frontmatter.get("description", "")) < 60:
        errors.append("Skill description 缺失或过短")
    if "allow_implicit_invocation: true" not in _read(root / "agents" / "openai.yaml"):
        errors.append("agents/openai.yaml 必须保持自动调用开启")

    prompt_count, prompt_ids = _validate_prompt_library(root, errors)
    source_text = _read(root / "references" / "source-map.md")
    source_ids = set(SOURCE_ID_RE.findall(source_text))
    if not source_ids:
        errors.append("source-map.md 中没有稳定来源 ID")
    prompt_text = _read(root / "references" / "prompt-library.md")
    for referenced in set(SOURCE_ID_RE.findall(prompt_text)):
        if referenced not in source_ids:
            errors.append(f"提示词库引用了未知来源 ID：{referenced}")

    index_text = prompt_text.split("## 索引", 1)[1].split("## 开始写与探索", 1)[0]
    indexed_ids = set(re.findall(r"`([a-z0-9][a-z0-9-]*)`", index_text))
    if indexed_ids != prompt_ids:
        missing = sorted(prompt_ids - indexed_ids)
        extra = sorted(indexed_ids - prompt_ids)
        if missing:
            errors.append(f"提示词索引缺少 ID：{', '.join(missing)}")
        if extra:
            errors.append(f"提示词索引包含未知 ID：{', '.join(extra)}")

    image = root / "assets" / "yuanjie-wechat-official-account.jpg"
    if _jpeg_has_exif(image):
        errors.append("公众号二维码图片仍包含 EXIF 元数据")
    if image.stat().st_size < 10_000:
        errors.append("公众号二维码图片文件异常小")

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
                errors.append(f"{relative}：包含禁止内容“{label}”")
        if AT_NAME_RE.search(scan_text):
            errors.append(f"{relative}：可能存在个人 @ 提及")
        for email in EMAIL_RE.findall(scan_text):
            if email not in ALLOWED_NAME_MARKERS and "noreply" not in email.lower():
                errors.append(f"{relative}：包含未列入允许名单的邮箱 {email}")

    if prompt_count < 8:
        errors.append(f"至少应有 8 条提示词，当前为 {prompt_count}")
    if prompt_count != len(EXPECTED_PROMPT_IDS):
        errors.append(f"提示词数量应为 {len(EXPECTED_PROMPT_IDS)}，当前为 {prompt_count}")

    methods_text = _read(root / "references" / "writing-methods.md")
    for marker in (
        "探索罗盘",
        "至少一个反差",
        "简短方向",
        "普通可选生活线索",
        "都不像我",
        "不要写直接可粘贴",
    ):
        if marker not in methods_text:
            errors.append(f"writing-methods.md 缺少探索罗盘要求：{marker}")
    chinese_required = {
        "SKILL.md": 100,
        "RIGHTS.md": 80,
        "THIRD-PARTY-NOTICES.md": 80,
        "CHANGELOG.md": 80,
        "references/writing-methods.md": 200,
        "references/writing-boundaries.md": 500,
        "references/prompt-library.md": 100,
        "references/source-map.md": 80,
        "docs/maintenance.md": 160,
        "docs/privacy.md": 80,
        "docs/acceptance-tests.md": 100,
    }
    for relative, minimum in chinese_required.items():
        text = _read(root / relative)
        count = len(re.findall(r"[\u4e00-\u9fff]", text))
        if count < minimum:
            errors.append(
                f"{relative} 的中文内容过少：至少应有 {minimum} 个汉字，当前为 {count}"
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=Path(__file__).resolve().parents[1])
    parser.add_argument("--tag", help="Expected release tag, for example v0.1.0")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    errors = validate(root, args.tag)
    if errors:
        print("校验失败：")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"校验通过：{root.name} v{(root / 'VERSION').read_text().strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Khởi tạo một project sản phẩm mới với TOP1% Builder Mind.

Usage:
    python3 scripts/init.py "ý tưởng của bạn" [--out my-product]

Tạo trong --out:
    AGENTS.md, mindset/, templates/, memory/ (giữ nguyên nếu đã có)
    .agents/skills/<skill>/  và  .claude/skills/<skill> (symlink, fallback copy)
    IDEA.md
"""
import argparse
import os
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
COPY_ITEMS = ["AGENTS.md", "mindset", "templates"]
MEMORY_FILES = ["decisions.jsonl", "experiments.md", "lessons.md"]


def link_or_copy(src, dst):
    """Tạo symlink tương đối; nếu hệ điều hành không cho phép thì copy."""
    if dst.is_symlink() or dst.exists():
        if dst.is_symlink() or dst.is_file():
            dst.unlink()
        else:
            shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        rel = os.path.relpath(src, dst.parent)
        dst.symlink_to(rel, target_is_directory=True)
    except OSError:
        shutil.copytree(src, dst)


def install_skills(dst):
    skills_src = ROOT / "skills"
    agents_dir = dst / ".agents" / "skills"
    claude_dir = dst / ".claude" / "skills"
    for skill in sorted(p for p in skills_src.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()):
        target = agents_dir / skill.name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(skill, target)
        link_or_copy(target, claude_dir / skill.name)
    return sorted(p.name for p in skills_src.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("idea", help="Mô tả ý tưởng sản phẩm (càng thật càng tốt)")
    parser.add_argument("--out", default="my-product", help="Thư mục sản phẩm sẽ tạo (mặc định: my-product)")
    args = parser.parse_args(argv)

    dst = pathlib.Path(args.out).expanduser().resolve()
    dst.mkdir(parents=True, exist_ok=True)

    for item in COPY_ITEMS:
        src = ROOT / item
        target = dst / item
        if src.is_dir():
            shutil.copytree(src, target, dirs_exist_ok=True)
        else:
            shutil.copy2(src, target)

    memory_dir = dst / "memory"
    memory_dir.mkdir(exist_ok=True)
    for name in MEMORY_FILES:
        target = memory_dir / name
        if not target.exists():
            shutil.copy2(ROOT / "memory" / name, target)

    skills = install_skills(dst)

    (dst / "IDEA.md").write_text(
        f"# Ý tưởng\n{args.idea}\n\n## Bước đầu tiên cho agent\n"
        "Đọc AGENTS.md. Chạy skill discover-problem, rồi council-review. Chưa code.\n",
        encoding="utf-8",
    )
    print(f"Đã tạo {dst} với {len(skills)} skill.")
    print("Mở bằng Claude Code / Codex / Cursor / OpenCode và nói: "
          "'Đọc AGENTS.md, chạy discover-problem cho IDEA.md'")
    return 0


if __name__ == "__main__":
    sys.exit(main())

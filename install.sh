#!/usr/bin/env bash
# Install TOP1% Builder Mind into a project directory.
#
# Usage:
#   ./install.sh [DEST]                 # from a clone (default DEST: .)
#   curl -fsSL https://raw.githubusercontent.com/MDC15/top1-builder-mind/main/install.sh | bash -s -- .
#
# What it writes into DEST:
#   AGENTS.md, mindset/, templates/      always refreshed
#   memory/decisions.jsonl|experiments.md|lessons.md   only created if missing
#   .agents/skills/<name>/               skills (portable Agent Skills layout)
#   .claude/skills/<name>                symlink to ../../.agents/skills/<name>
#                                         (falls back to a copy if symlinks fail)
set -euo pipefail

usage() {
  cat <<'EOF'
Install TOP1% Builder Mind into a project directory.

Usage:
  ./install.sh [DEST]

Environment:
  TOP1_REPO   GitHub owner/repo for remote install
              (default: MDC15/top1-builder-mind)
  TOP1_REF    Branch or tag for remote install (default: main)

Examples:
  bash install.sh .
  curl -fsSL https://raw.githubusercontent.com/MDC15/top1-builder-mind/main/install.sh | bash -s -- .

Existing memory/* files are never overwritten.
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

DEST="${1:-.}"
SCRIPT_DIR=""
if [[ -n "${BASH_SOURCE[0]:-}" && -f "${BASH_SOURCE[0]}" ]]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

CLEANUP_DIR=""
cleanup() {
  if [[ -n "$CLEANUP_DIR" ]]; then
    rm -rf "$CLEANUP_DIR"
  fi
}
trap cleanup EXIT

if [[ -n "$SCRIPT_DIR" && -f "$SCRIPT_DIR/AGENTS.md" && -d "$SCRIPT_DIR/skills" ]]; then
  SRC="$SCRIPT_DIR"
else
  REPO="${TOP1_REPO:-MDC15/top1-builder-mind}"
  REF="${TOP1_REF:-main}"
  URL="https://codeload.github.com/${REPO}/tar.gz/${REF}"
  CLEANUP_DIR="$(mktemp -d)"
  echo "Downloading ${REPO}@${REF}..."
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$URL" -o "$CLEANUP_DIR/src.tar.gz"
  elif command -v wget >/dev/null 2>&1; then
    wget -qO "$CLEANUP_DIR/src.tar.gz" "$URL"
  else
    echo "ERROR: cần curl hoặc wget để cài từ xa. Hãy clone repo rồi chạy ./install.sh." >&2
    exit 1
  fi
  tar -xzf "$CLEANUP_DIR/src.tar.gz" -C "$CLEANUP_DIR"
  SRC="$(find "$CLEANUP_DIR" -maxdepth 2 -type f -name AGENTS.md -print -quit | xargs -r dirname)"
  if [[ -z "$SRC" || ! -d "$SRC/skills" ]]; then
    echo "ERROR: không tìm thấy AGENTS.md/skills/ trong gói tải về." >&2
    exit 1
  fi
fi

mkdir -p "$DEST/memory"
cp "$SRC/AGENTS.md" "$DEST/AGENTS.md"
cp -R "$SRC/mindset" "$SRC/templates" "$DEST/"

for f in decisions.jsonl experiments.md lessons.md; do
  if [[ ! -e "$DEST/memory/$f" ]]; then
    cp "$SRC/memory/$f" "$DEST/memory/$f"
  fi
done

mkdir -p "$DEST/.agents/skills" "$DEST/.claude/skills"
count=0
for skill_dir in "$SRC"/skills/*/; do
  [[ -f "$skill_dir/SKILL.md" ]] || continue
  name="$(basename "$skill_dir")"
  rm -rf "$DEST/.agents/skills/$name"
  cp -R "$skill_dir" "$DEST/.agents/skills/$name"
  link="$DEST/.claude/skills/$name"
  rm -rf "$link"
  if ! ln -s "../../.agents/skills/$name" "$link" 2>/dev/null; then
    cp -R "$DEST/.agents/skills/$name" "$link"
  fi
  count=$((count + 1))
done

echo "Installed TOP1% Builder Mind into $DEST (${count} skills)."
echo "Next: open your agent in $DEST and ask: Đọc AGENTS.md, chạy discover-problem cho ý tưởng của tôi."

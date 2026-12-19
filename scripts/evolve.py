#!/usr/bin/env python3
"""Đọc memory/decisions.jsonl và tổng kết những dự đoán chưa đo / bài học đã có.

Usage:
    python3 scripts/evolve.py [DECISIONS.jsonl]
"""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_DECISIONS = ROOT / "memory" / "decisions.jsonl"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decisions", nargs="?", default=str(DEFAULT_DECISIONS),
                        help="Đường dẫn file decisions.jsonl")
    args = parser.parse_args(argv)

    path = pathlib.Path(args.decisions)
    if not path.is_file():
        parser.error(f"Không tìm thấy file: {path}")

    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            parser.error(f"{path}:{n}: JSON không hợp lệ ({exc})")

    done = [row for row in rows if row.get("outcome")]
    print(f"Decisions: {len(rows)} | Đã có kết quả: {len(done)} | Chưa đo: {len(rows) - len(done)}")
    for row in rows:
        if not row.get("outcome"):
            print("CHƯA ĐO:", row.get("decision", "?"), "| dự đoán:", row.get("prediction", "?"))
    lessons = [row["lesson"] for row in done if row.get("lesson")]
    print("\nBài học đã ghi:", len(lessons))
    for lesson in lessons:
        print("-", lesson)
    print("\nLuật evolve: chỉ đề xuất sửa skill khi cùng một mẫu sai lặp lại >=2 lần và có số đo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

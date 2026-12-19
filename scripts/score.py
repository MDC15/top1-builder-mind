#!/usr/bin/env python3
"""Chấm điểm một case eval theo rubric 7 trục (thang 0-100).

Usage:
    python3 scripts/score.py [CASE.json] [--json]

Mặc định chấm evals/cases/case-01.json (đường dẫn tính từ gốc repo,
nên chạy được từ bất kỳ thư mục nào).
"""
import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_CASE = ROOT / "evals" / "cases" / "case-01.json"

WEIGHTS = {
    "problem": 20,
    "subtraction": 15,
    "wow": 15,
    "speed": 15,
    "distribution": 15,
    "engineering": 10,
    "reflection": 10,
}


def total_score(scores):
    missing = [key for key in WEIGHTS if key not in scores]
    if missing:
        raise ValueError(f"Thiếu trục điểm: {', '.join(missing)}")
    return sum(scores[key] / 10 * weight for key, weight in WEIGHTS.items())


def verdict(total):
    if total >= 80:
        return "TOP1% behavior"
    if total >= 60:
        return "Khá, cần council lại"
    return "Agent trung bình — dừng code, quay lại discover-problem"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", default=str(DEFAULT_CASE), help="Đường dẫn file case JSON")
    parser.add_argument("--json", action="store_true", help="In kết quả dạng JSON")
    args = parser.parse_args(argv)

    path = pathlib.Path(args.case)
    if not path.is_file():
        parser.error(f"Không tìm thấy case: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    try:
        total = total_score(data["scores"])
    except KeyError as exc:
        parser.error(f"Case thiếu trường {exc}")
    weakest = min(data["scores"], key=data["scores"].get)

    if args.json:
        print(json.dumps({
            "case": str(path),
            "idea": data.get("idea", ""),
            "total": round(total),
            "scores": data["scores"],
            "weakest": weakest,
            "verdict": verdict(total),
            "notes": data.get("notes", ""),
        }, ensure_ascii=False, indent=2))
        return 0

    print(f"Idea: {data.get('idea', '')}")
    print(f"Score: {total:.0f}/100")
    for key, weight in WEIGHTS.items():
        print(f"- {key}: {data['scores'][key]}/10")
    print("Verdict:", verdict(total))
    print(f"Điểm yếu nhất: {weakest} -> sửa cái này trước, đừng thêm tính năng.")
    if data.get("notes"):
        print("Notes:", data["notes"])
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Xuất dashboard HTML trực quan hóa dữ liệu eval + memory của TOP1% Builder Mind."""
import argparse
import html
import json
import math
import pathlib
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEIGHTS = {
    "problem": 20,
    "subtraction": 15,
    "wow": 15,
    "speed": 15,
    "distribution": 15,
    "engineering": 10,
    "reflection": 10,
}
LABELS = {
    "problem": "Problem clarity",
    "subtraction": "Subtraction",
    "wow": "Wow / Taste",
    "speed": "Speed to learn",
    "distribution": "Distribution / Pricing",
    "engineering": "Engineering judgment",
    "reflection": "Reflection",
}
COLORS = ["#22c55e", "#f97316", "#3b82f6", "#a855f7", "#ec4899"]
REF_COLORS = ["#3b82f6", "#a855f7", "#ec4899"]


def total_score(scores):
    return sum(scores[k] / 10 * w for k, w in WEIGHTS.items())


def verdict(total):
    if total >= 80:
        return "TOP1% behavior", "good"
    if total >= 60:
        return "Khá, cần council lại", "ok"
    return "Trung bình — quay lại discover-problem", "bad"


def load_cases(cases_dir):
    cases = []
    for path in sorted(cases_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        cases.append({"file": path.name, **data})
    return cases


def load_decisions(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_experiment(path):
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def radar_svg(cases, colors=None):
    colors = colors or COLORS
    cx, cy, r = 210, 210, 150
    keys = list(WEIGHTS)
    n = len(keys)
    angles = [(-90 + i * 360 / n) * math.pi / 180 for i in range(n)]

    def point(i, value):
        dist = r * value / 10
        return cx + dist * math.cos(angles[i]), cy + dist * math.sin(angles[i])

    parts = [f'<svg viewBox="-95 0 545 430" class="radar" role="img" aria-label="Biểu đồ radar điểm các chiều">']
    for ring in (2, 4, 6, 8, 10):
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (point(i, ring) for i in range(n)))
        parts.append(f'<polygon points="{pts}" class="grid"/>')
    for i in range(n):
        x, y = point(i, 10)
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" class="grid"/>')
        lx, ly = point(i, 11.7)
        anchor = "middle"
        if lx > cx + 10:
            anchor = "start"
        elif lx < cx - 10:
            anchor = "end"
        parts.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" class="axis-label">{html.escape(LABELS[keys[i]])}</text>'
        )
    for idx, case in enumerate(cases):
        color = colors[idx % len(colors)]
        pts = " ".join(
            f"{x:.1f},{y:.1f}" for x, y in (point(i, case["scores"].get(k, 0)) for i, k in enumerate(keys))
        )
        parts.append(f'<polygon points="{pts}" fill="{color}33" stroke="{color}" stroke-width="2"/>')
        for i, k in enumerate(keys):
            x, y = point(i, case["scores"].get(k, 0))
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{color}"/>')
    parts.append("</svg>")
    return "".join(parts)


def resolve_experiment(experiment, cases):
    if not experiment:
        return None
    by_file = {c["file"]: c for c in cases}
    before = by_file.get(experiment.get("before"))
    after = by_file.get(experiment.get("after"))
    if not before or not after:
        return None
    return {
        "before": before,
        "after": after,
        "before_total": total_score(before["scores"]),
        "after_total": total_score(after["scores"]),
    }


def experiment_html(experiment, resolved):
    before, after = resolved["before"], resolved["after"]
    bt, at = resolved["before_total"], resolved["after_total"]
    delta = at - bt
    rules = experiment.get("prediction_rules") or {}
    check = ""
    if rules:
        ok = (
            bt <= rules.get("before_max", 60)
            and at >= rules.get("after_min", 80)
            and delta >= rules.get("min_delta", 30)
        )
        check = (
            f'<span class="badge good">Dự đoán đúng</span>'
            if ok
            else '<span class="badge warn">Dự đoán sai — xem lại rubric</span>'
        )

    return f"""
  <section class="card exp-hero">
    <div class="exp-head">
      <div class="exp-copy">
        <h2>Thử nghiệm trước/sau — <a href="{html.escape(experiment.get('subject', ''))}" target="_blank" rel="noopener">{html.escape(experiment.get('subject', 'N/A'))}</a></h2>
        <p class="muted">{html.escape(experiment.get('task', ''))}</p>
        <p class="muted">Cách đo: cùng brief, 2 lần chạy độc lập, chấm bằng evals/rubric.md rồi cho scripts/score.py tính điểm. Điểm là đánh giá rubric, không phải LLM judge.</p>
      </div>
      <div class="exp-scores">
        <div class="exp-score before"><span>{bt:.0f}</span>Trước · không skills</div>
        <div class="exp-arrow">→</div>
        <div class="exp-score after"><span>{at:.0f}</span>Sau · Builder Mind</div>
        <div class="exp-delta good">{delta:+.1f}</div>
      </div>
    </div>
    <p class="prediction">Dự đoán ghi trước khi chấm: {html.escape(experiment.get('prediction', '—'))} {check}</p>
  </section>
"""


def experiment_details_html(experiment, resolved):
    before, after = resolved["before"], resolved["after"]
    delta = resolved["after_total"] - resolved["before_total"]

    delta_rows = []
    for key, weight in WEIGHTS.items():
        b, a = before["scores"].get(key, 0), after["scores"].get(key, 0)
        d = a - b
        cls = "good" if d > 0 else "bad" if d < 0 else "flat"
        delta_rows.append(
            f"""<div class="delta-row">
              <div class="delta-label">{html.escape(LABELS[key])} <span class="muted">({weight}%)</span></div>
              <div class="delta-bars">
                <div class="bar-track"><div class="bar-fill" style="width:{b * 10}%;background:#ef4444"></div></div>
                <div class="bar-track"><div class="bar-fill" style="width:{a * 10}%;background:#22c55e"></div></div>
              </div>
              <div class="delta-val">{b}/10</div>
              <div class="delta-val">{a}/10</div>
              <div class="delta-chip {cls}">{d:+d}</div>
            </div>"""
        )

    diff_rows = []
    for key, label in experiment.get("diff_keys", []):
        b = before.get("run", {}).get(key, "—")
        a = after.get("run", {}).get(key, "—")
        diff_rows.append(
            f"""<tr>
              <td>{html.escape(label)}</td>
              <td>{html.escape(str(b))}</td>
              <td>{html.escape(str(a))}</td>
            </tr>"""
        )

    return f"""
  <h2 class="section">Vì sao chênh {delta:.1f} điểm</h2>
  <section class="card">
    <div class="delta-legend"><span class="legend-item"><i style="background:#ef4444"></i>Trước</span><span class="legend-item"><i style="background:#22c55e"></i>Sau</span></div>
    <div class="deltas">{"".join(delta_rows)}</div>
  </section>

  <h2 class="section">Cùng một brief, hai chuỗi quyết định</h2>
  <section class="card">
    <table class="diff-table">
      <thead><tr><th>Hạng mục</th><th class="before-col">Trước (không skills)</th><th class="after-col">Sau (Builder Mind)</th></tr></thead>
      <tbody>{"".join(diff_rows)}</tbody>
    </table>
  </section>
"""


def build_html(cases, decisions, skills_count, mindset_count, experiment=None):
    totals = [total_score(c["scores"]) for c in cases]
    avg_total = sum(totals) / len(totals) if totals else 0
    measured = sum(1 for d in decisions if d.get("outcome"))

    resolved = resolve_experiment(experiment, cases)
    radar_cases = [resolved["before"], resolved["after"]] if resolved else cases
    radar_colors = ["#ef4444", "#22c55e"] if resolved else COLORS

    case_colors = {}
    if resolved:
        case_colors[resolved["before"]["file"]] = "#ef4444"
        case_colors[resolved["after"]["file"]] = "#22c55e"
    ref_idx = 0
    for case in cases:
        if case["file"] not in case_colors:
            case_colors[case["file"]] = REF_COLORS[ref_idx % len(REF_COLORS)]
            ref_idx += 1

    cards_html = []
    for case, total in zip(cases, totals):
        color = case_colors[case["file"]]
        label, cls = verdict(total)
        weakest = min(case["scores"], key=case["scores"].get)
        bars = []
        for key, weight in WEIGHTS.items():
            val = case["scores"].get(key, 0)
            bars.append(
                f"""<div class="bar-row">
                  <div class="bar-label">{html.escape(LABELS[key])} <span class="muted">({weight}%)</span></div>
                  <div class="bar-track"><div class="bar-fill" style="width:{val * 10}%;background:{color}"></div></div>
                  <div class="bar-value">{val}/10</div>
                </div>"""
            )
        cards_html.append(
            f"""<article class="card case-card">
              <div class="case-head">
                <div>
                  <h3>{html.escape(case.get("idea", "Không tên"))}</h3>
                  <span class="muted">{html.escape(case["file"])}</span>
                </div>
                <div class="score-badge" style="border-color:{color};color:{color}">{total:.0f}<span>/100</span></div>
              </div>
              <div class="verdict {cls}">{html.escape(label)}</div>
              <p class="notes">{html.escape(case.get("notes", ""))}</p>
              <div class="bars">{"".join(bars)}</div>
              <p class="weakest">Điểm yếu nhất: <strong>{html.escape(LABELS[weakest])}</strong> — sửa cái này trước.</p>
            </article>"""
        )

    legend = "".join(
        f'<span class="legend-item"><i style="background:{radar_colors[i % len(radar_colors)]}"></i>{html.escape(c.get("idea", c["file"]))} ({total_score(c["scores"]):.0f})</span>'
        for i, c in enumerate(radar_cases)
    )

    decision_rows = []
    for d in decisions:
        done = bool(d.get("outcome"))
        badge = '<span class="badge good">Đã đo</span>' if done else '<span class="badge warn">Chưa đo</span>'
        decision_rows.append(
            f"""<tr>
              <td>{html.escape(str(d.get("date", "—")))}</td>
              <td>{html.escape(str(d.get("decision", "—")))}</td>
              <td>{html.escape(str(d.get("prediction", "—")))}</td>
              <td>{html.escape(str(d.get("outcome") or "—"))}</td>
              <td>{badge}</td>
            </tr>"""
        )
    if not decision_rows:
        decision_rows.append('<tr><td colspan="5" class="muted">Chưa có decision nào trong memory/decisions.jsonl</td></tr>')

    strongest = max(cases, key=lambda c: total_score(c["scores"])) if cases else None
    weakest_case = min(cases, key=lambda c: total_score(c["scores"])) if cases else None

    exp_hero = experiment_html(experiment, resolved) if resolved else ""
    exp_details = experiment_details_html(experiment, resolved) if resolved else ""
    subtitle = (
        f"Thử nghiệm trước/sau trên {html.escape(experiment.get('subject', ''))} · memory và tài nguyên của repo"
        if resolved
        else "Trực quan hóa dữ liệu eval, memory và tài nguyên của dự án"
    )
    radar_title = "Radar — trước vs sau (7 chiều)" if resolved else "Radar — 7 chiều năng lực"
    if resolved:
        bt, at = resolved["before_total"], resolved["after_total"]
        stats_html = f"""
    <div class="stat"><div class="value" style="color:#ef4444">{bt:.0f}/100</div><div class="label">Trước · không skills</div></div>
    <div class="stat"><div class="value" style="color:#22c55e">{at:.0f}/100</div><div class="label">Sau · Builder Mind</div></div>
    <div class="stat"><div class="value">{at - bt:+.1f}</div><div class="label">Chênh lệch</div></div>
    <div class="stat"><div class="value">{measured}/{len(decisions)}</div><div class="label">Decision đã đo kết quả</div></div>
    <div class="stat"><div class="value">{skills_count}</div><div class="label">Skills sẵn dùng</div></div>
    <div class="stat"><div class="value">{mindset_count}</div><div class="label">File mindset</div></div>
    <div class="stat"><div class="value">{len(cases)}</div><div class="label">Case eval trong repo</div></div>"""
    else:
        stats_html = f"""
    <div class="stat"><div class="value">{len(cases)}</div><div class="label">Ý tưởng được eval</div></div>
    <div class="stat"><div class="value">{avg_total:.0f}/100</div><div class="label">Điểm trung bình</div></div>
    <div class="stat"><div class="value">{max(totals):.0f}/100</div><div class="label">Điểm cao nhất</div></div>
    <div class="stat"><div class="value">{len(decisions)}</div><div class="label">Decision trong memory</div></div>
    <div class="stat"><div class="value">{measured}/{len(decisions)}</div><div class="label">Decision đã đo kết quả</div></div>
    <div class="stat"><div class="value">{skills_count}</div><div class="label">Skills sẵn dùng</div></div>
    <div class="stat"><div class="value">{mindset_count}</div><div class="label">File mindset</div></div>"""

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TOP1% Builder Mind — Data Dashboard</title>
<style>
  :root {{
    --bg: #0b1020; --panel: #121a2f; --panel-2: #18233d; --text: #e5ecff;
    --muted: #8b9bc2; --border: #243255; --good: #22c55e; --ok: #f59e0b; --bad: #ef4444;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 32px 20px 60px; color: var(--text);
    font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
    background: radial-gradient(1200px 600px at 20% -10%, #1b2a55 0%, var(--bg) 55%) fixed;
  }}
  .wrap {{ max-width: 1180px; margin: 0 auto; }}
  header h1 {{ margin: 0 0 6px; font-size: 28px; letter-spacing: -.3px; }}
  header p {{ margin: 0; color: var(--muted); }}
  .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 14px; margin: 24px 0; }}
  .stat {{ background: var(--panel); border: 1px solid var(--border); border-radius: 14px; padding: 16px 18px; }}
  .stat .value {{ font-size: 26px; font-weight: 700; }}
  .stat .label {{ color: var(--muted); font-size: 13px; margin-top: 4px; }}
  .grid {{ display: grid; grid-template-columns: 1.05fr .95fr; gap: 18px; align-items: start; }}
  @media (max-width: 900px) {{ .grid {{ grid-template-columns: 1fr; }} }}
  .card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 16px; padding: 20px; }}
  .card h2 {{ margin: 0 0 14px; font-size: 17px; }}
  .card h3 {{ margin: 0; font-size: 17px; }}
  .muted {{ color: var(--muted); font-size: 13px; }}
  .radar {{ width: 100%; height: auto; display: block; }}
  .radar .grid {{ fill: none; stroke: #2b3b63; stroke-width: 1; }}
  .radar .axis-label {{ fill: #aebad8; font-size: 11px; }}
  .legend {{ display: flex; flex-wrap: wrap; gap: 10px 16px; margin-top: 10px; font-size: 13px; color: var(--muted); }}
  .legend-item {{ display: inline-flex; align-items: center; gap: 6px; }}
  .legend-item i {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; }}
  .case-card + .case-card {{ margin-top: 16px; }}
  .case-head {{ display: flex; justify-content: space-between; gap: 14px; align-items: flex-start; }}
  .score-badge {{ border: 2px solid; border-radius: 12px; padding: 6px 12px; font-size: 24px; font-weight: 800; white-space: nowrap; }}
  .score-badge span {{ font-size: 12px; opacity: .7; font-weight: 600; }}
  .verdict {{ display: inline-block; margin: 10px 0 6px; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
  .verdict.good {{ background: #14532d55; color: #86efac; border: 1px solid #22c55e55; }}
  .verdict.ok {{ background: #78350f55; color: #fcd34d; border: 1px solid #f59e0b55; }}
  .verdict.bad {{ background: #7f1d1d55; color: #fca5a5; border: 1px solid #ef444455; }}
  .notes {{ margin: 6px 0 14px; color: #c6d2ee; font-size: 14px; }}
  .bars {{ display: grid; gap: 8px; }}
  .bar-row {{ display: grid; grid-template-columns: 185px 1fr 44px; gap: 10px; align-items: center; font-size: 13px; }}
  @media (max-width: 560px) {{ .bar-row {{ grid-template-columns: 130px 1fr 40px; }} }}
  .bar-label {{ color: #c6d2ee; }}
  .bar-track {{ height: 9px; border-radius: 999px; background: #0c1428; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 999px; }}
  .bar-value {{ text-align: right; color: var(--muted); font-variant-numeric: tabular-nums; }}
  .weakest {{ margin: 14px 0 0; font-size: 13px; color: var(--muted); }}
  .weakest strong {{ color: var(--text); }}
  h2.section {{ margin: 28px 0 12px; font-size: 18px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ text-align: left; padding: 11px 12px; border-bottom: 1px solid var(--border); vertical-align: top; }}
  th {{ color: var(--muted); font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }}
  tr:last-child td {{ border-bottom: none; }}
  .badge {{ display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 12px; font-weight: 600; white-space: nowrap; }}
  .badge.good {{ background: #14532d; color: #86efac; }}
  .badge.warn {{ background: #78350f; color: #fcd34d; }}
  .weights {{ display: grid; gap: 9px; }}
  .weight-row {{ display: grid; grid-template-columns: 190px 1fr 38px; gap: 10px; align-items: center; font-size: 13px; }}
  .weight-fill {{ height: 9px; border-radius: 999px; background: linear-gradient(90deg, #3b82f6, #a855f7); }}
  footer {{ margin-top: 30px; color: var(--muted); font-size: 12px; text-align: center; }}
  .pill {{ display: inline-block; background: var(--panel-2); border: 1px solid var(--border); border-radius: 999px; padding: 4px 10px; margin: 0 6px 6px 0; font-size: 12px; color: #c6d2ee; }}
  .exp-hero {{ margin: 24px 0 0; }}
  .exp-head {{ display: flex; justify-content: space-between; gap: 22px; align-items: center; flex-wrap: wrap; }}
  .exp-copy {{ max-width: 640px; }}
  .exp-copy h2 {{ margin: 0 0 8px; font-size: 20px; }}
  .exp-copy h2 a {{ color: #93c5fd; }}
  .exp-copy p {{ margin: 4px 0; }}
  .exp-scores {{ display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }}
  .exp-score {{ background: var(--panel-2); border: 1px solid var(--border); border-radius: 14px; padding: 12px 16px; text-align: center; font-size: 12px; color: var(--muted); min-width: 128px; }}
  .exp-score span {{ display: block; font-size: 32px; font-weight: 800; line-height: 1.1; }}
  .exp-score.before span {{ color: #ef4444; }}
  .exp-score.after span {{ color: #22c55e; }}
  .exp-arrow {{ color: var(--muted); font-size: 22px; }}
  .exp-delta {{ font-weight: 800; font-size: 20px; border-radius: 999px; padding: 8px 14px; white-space: nowrap; }}
  .exp-delta.good {{ background: #14532d55; color: #86efac; border: 1px solid #22c55e55; }}
  .prediction {{ margin: 16px 0 0; padding-top: 14px; border-top: 1px solid var(--border); color: #c6d2ee; font-size: 14px; }}
  .delta-legend {{ display: flex; gap: 18px; font-size: 12px; color: var(--muted); margin-bottom: 12px; }}
  .deltas {{ display: grid; gap: 10px; }}
  .delta-row {{ display: grid; grid-template-columns: 200px 1fr 48px 48px 56px; gap: 10px; align-items: center; font-size: 13px; }}
  @media (max-width: 640px) {{ .delta-row {{ grid-template-columns: 118px 1fr 34px 34px 44px; gap: 6px; font-size: 11px; }} }}
  .delta-label {{ color: #c6d2ee; }}
  .delta-bars {{ display: grid; gap: 3px; }}
  .delta-bars .bar-track {{ height: 6px; }}
  .delta-val {{ text-align: right; color: var(--muted); font-variant-numeric: tabular-nums; }}
  .delta-chip {{ text-align: center; border-radius: 999px; font-size: 12px; font-weight: 700; padding: 2px 0; font-variant-numeric: tabular-nums; }}
  .delta-chip.good {{ background: #14532d55; color: #86efac; }}
  .delta-chip.bad {{ background: #7f1d1d55; color: #fca5a5; }}
  .delta-chip.flat {{ background: var(--panel-2); color: var(--muted); }}
  .diff-table td {{ font-size: 13.5px; }}
  .diff-table th.before-col {{ color: #fca5a5; }}
  .diff-table th.after-col {{ color: #86efac; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>TOP1% Builder Mind — Data Dashboard</h1>
    <p>{subtitle} · Xuất lúc {datetime.now().strftime("%Y-%m-%d %H:%M")}</p>
  </header>

  <section class="stats">{stats_html}
  </section>
  {exp_hero}
  <div class="grid">
    <section class="card">
      <h2>{radar_title}</h2>
      {radar_svg(radar_cases, radar_colors)}
      <div class="legend">{legend}</div>
    </section>

    <section class="card">
      <h2>Trọng số rubric (tổng 100)</h2>
      <div class="weights">
        {"".join(
          f'<div class="weight-row"><div>{html.escape(LABELS[k])}</div>'
          f'<div class="bar-track"><div class="weight-fill" style="width:{w * 2.5}%"></div></div>'
          f'<div class="bar-value">{w}</div></div>'
          for k, w in WEIGHTS.items()
        )}
      </div>
      <h2 style="margin-top:22px">Tóm tắt nhanh</h2>
      <p class="weakest">Mạnh nhất: <strong>{html.escape(strongest.get("idea", "—") if strongest else "—")}</strong></p>
      <p class="weakest">Yếu nhất: <strong>{html.escape(weakest_case.get("idea", "—") if weakest_case else "—")}</strong></p>
      <p style="margin-top:14px">
        <span class="pill">AGENTS.md always-on</span>
        <span class="pill">Council 7 ghế</span>
        <span class="pill">Rubric có số đo</span>
        <span class="pill">Memory phản tư</span>
      </p>
    </section>
  </div>
  {exp_details}
  <h2 class="section">Chi tiết từng case</h2>
  {"".join(cards_html)}

  <h2 class="section">Memory — Decision Log</h2>
  <section class="card">
    <table>
      <thead><tr><th>Ngày</th><th>Quyết định</th><th>Dự đoán</th><th>Kết quả thật</th><th>Trạng thái</th></tr></thead>
      <tbody>{"".join(decision_rows)}</tbody>
    </table>
  </section>

  <footer>Generated by scripts/visualize.py · TOP1% Builder Mind</footer>
</div>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", default=str(ROOT / "evals" / "cases"), help="Thư mục chứa case eval JSON")
    parser.add_argument("--decisions", default=str(ROOT / "memory" / "decisions.jsonl"), help="File decisions.jsonl")
    parser.add_argument("--experiment", default=str(ROOT / "evals" / "experiment.json"), help="File mô tả thử nghiệm trước/sau (tuỳ chọn)")
    parser.add_argument("--out", default=str(ROOT / "report.html"), help="Đường dẫn file HTML đầu ra")
    args = parser.parse_args()

    cases = load_cases(pathlib.Path(args.cases))
    decisions = load_decisions(pathlib.Path(args.decisions))
    experiment = load_experiment(pathlib.Path(args.experiment))
    skills_count = len(list((ROOT / "skills").glob("*/SKILL.md")))
    mindset_count = len(list((ROOT / "mindset").glob("*.md")))

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_html(cases, decisions, skills_count, mindset_count, experiment), encoding="utf-8")
    print(f"Đã xuất dashboard: {out} ({out.stat().st_size:,} bytes)")
    print(f"Cases: {len(cases)} | Decisions: {len(decisions)} | Skills: {skills_count} | Mindset: {mindset_count}")
    if experiment:
        resolved = resolve_experiment(experiment, cases)
        if resolved:
            print(f"Experiment: {experiment.get('subject')} | {resolved['before_total']:.0f} -> {resolved['after_total']:.0f}")
        else:
            print("CẢNH BÁO: experiment.json không khớp case before/after nào — bỏ qua phần so sánh.")


if __name__ == "__main__":
    main()

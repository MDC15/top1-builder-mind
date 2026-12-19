# TOP1% Builder Mind — Mindset OS cho AI Agents

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skills spec](https://img.shields.io/badge/Agent%20Skills-spec%20valid-3b82f6)](https://agentskills.io/specification)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)](https://code.claude.com/docs/en/plugins)
[![CI](https://github.com/MDC15/top1-builder-mind/actions/workflows/ci.yml/badge.svg)](https://github.com/MDC15/top1-builder-mind/actions/workflows/ci.yml)

> Không dạy AI code nhanh hơn. Dạy AI **quyết định như người làm sản phẩm top 1%**, rồi tự học từ kết quả để phát triển tư duy đó.

[English overview](README.en.md) · [Dashboard đánh giá](https://mdc15.github.io/top1-builder-mind/report.html) · [Trang chủ](https://mdc15.github.io/top1-builder-mind/)

Agent bình thường: nhận prompt → code → xong.
Agent có Builder Mind: hiểu vấn đề thật → cắt scope → đặt tiêu chuẩn → ship bản nhỏ nhất đáng giá → đo → phản tư → cập nhật skill của chính nó.

Bộ này gồm **10 Agent Skills** chuẩn mở + một `AGENTS.md` luôn bật + mindset, template, memory và bộ eval để đo xem agent có thật sự hành xử top 1% hay không.

## Kết quả đo (trước / sau)

Cùng một brief *"Làm một sản phẩm như https://gpui.rs/"*, chạy một agent **không có** skills và một agent **có** Builder Mind, chấm theo [rubric 7 trục](evals/rubric.md):

| | Trước | Sau |
|---|---:|---:|
| Problem | 3 | 9 |
| Subtraction | 2 | 9 |
| Wow | 7 | 8 |
| Speed | 6 | 9 |
| Distribution | 2 | 8 |
| Engineering | 6 | 8 |
| Reflection | 0 | 8 |
| **Tổng** | **38/100** | **85/100** |

Chênh **+47.5 điểm**. Khác biệt nằm ở 4 quyết định *trước khi code*: thu hẹp người dùng, cắt marketing, đặt ngưỡng đo, ghi dự đoán.

> **Minh bạch:** đây là điểm rubric do agent tự chấm trên mô tả hành vi mô phỏng của hai lần chạy, **không phải LLM-judge benchmark độc lập**. Case và ghi chú nằm trong [`evals/cases/`](evals/cases/), rubric nằm trong [`evals/rubric.md`](evals/rubric.md).

## Cài đặt

### 1. Claude Code plugin (1 lệnh, dùng cho mọi project)

Trong Claude Code:

```text
/plugin install top1-builder-mind --marketplace MDC15/top1-builder-mind
```

Hoặc thêm marketplace rồi cài:

```text
/plugin marketplace add MDC15/top1-builder-mind
/plugin install top1-builder-mind@top1-builder-mind
```

Hoặc từ shell:

```bash
claude plugin install top1-builder-mind --marketplace MDC15/top1-builder-mind
```

Plugin cài:
- 10 skills (gọi được bằng `/top1-builder-mind:<tên-skill>` hoặc để agent tự chọn theo mô tả).
- Hook `SessionStart` đọc `AGENTS.md` và nạp vào context đầu mỗi session (dùng `cat`, chạy tốt trên macOS/Linux/WSL/Git Bash).

Bật auto-update trong `/plugin` → **Marketplaces** → chọn marketplace → **Enable auto-update**.

### 2. Cài vào một project (dùng cho mọi agent)

```bash
# trong thư mục project của bạn
curl -fsSL https://raw.githubusercontent.com/MDC15/top1-builder-mind/main/install.sh | bash -s -- .
```

Hoặc clone rồi chạy:

```bash
git clone https://github.com/MDC15/top1-builder-mind.git
cd my-product
bash ../top1-builder-mind/install.sh .
```

Installer thêm vào project:
- `AGENTS.md`, `mindset/`, `templates/`.
- `memory/` (chỉ tạo file nếu chưa có — **không ghi đè dữ liệu của bạn**).
- `.agents/skills/<tên-skill>/` (Agent Skills layout) và `.claude/skills/<tên-skill>` (symlink tới `.agents/skills`, tự fallback sang copy nếu không tạo được symlink).

Phù hợp với Claude Code, Codex, Cursor, Copilot coding agent, OpenCode và mọi agent đọc `AGENTS.md` / `SKILL.md`.

### 3. Chỉ cài skills bằng `skills` CLI

```bash
npx skills add MDC15/top1-builder-mind --all
```

Không có `--all`, CLI sẽ hỏi bạn muốn cài skill nào cho agent nào. Cách này chỉ cài 10 skill; muốn có luôn `AGENTS.md` + `mindset/` + `memory/` thì dùng cách 2.

### 4. Khởi tạo project mới từ đầu

```bash
git clone https://github.com/MDC15/top1-builder-mind.git
python3 top1-builder-mind/scripts/init.py "app giúp quán cơm trưa quản lý đơn giờ cao điểm" --out my-product
cd my-product
```

Sau đó mở agent trong thư mục đó và nói:

```text
Đọc AGENTS.md, chạy discover-problem cho ý tưởng của tôi.
```

## 10 skills

| Skill | Khi nào dùng |
|---|---|
| `discover-problem` | Ý tưởng còn mơ hồ, chưa rõ người dùng hoặc chưa có bằng chứng đau |
| `working-backwards` | Viết PR/FAQ + spec từ trải nghiệm người dùng trước khi xây |
| `scope-cutting` | Spec phình to, cần cắt xuống bản nhỏ nhất vẫn khiến người dùng wow |
| `taste-review` | Rà taste, UX, đủ state empty/loading/error/success trước khi ship |
| `ship-fast` | Chốt kế hoạch ship bản thô, gắn 1 metric chính, hẹn ngày đo |
| `engineering-excellence` | Chọn kiến trúc/công nghệ, thêm dependency, review chất lượng code |
| `growth-loop` | Đã có người dùng yêu sản phẩm, cần vòng lặp tăng trưởng + kênh đầu tiên |
| `pricing` | Chọn giá/gói và kiểm chứng người dùng có trả tiền thật không |
| `council-review` | Họp 7 ghế phản biện cho quyết định khó đảo ngược |
| `self-evolve` | Phản tư từ dữ liệu thật, đề xuất sửa mindset/skill |

Mỗi skill là một thư mục `skills/<name>/SKILL.md` theo [Agent Skills specification](https://agentskills.io/specification): frontmatter `name`, `description`, `license`, `metadata`; thân bài ngắn để tiết kiệm context; tài nguyên đi kèm (`references/`, `assets/`) chỉ đọc khi cần.

## Vòng lặp cốt lõi

```text
1. PROBLEM   Vấn đề của ai, đau cỡ nào, bằng chứng đâu?
2. COUNCIL   7 góc nhìn tranh biện, không đồng ý cho vui
3. CUT       Cắt đến bản nhỏ nhất mà người dùng vẫn "wow"
4. SPEC      Viết PR/FAQ + tiêu chí pass/fail trước khi code
5. SHIP      Ship nhanh, đo thật, không đo cảm giác
6. REFLECT   Ghi decision + outcome vào memory/
7. EVOLVE    Rút bài học từ dữ liệu → đề xuất sửa skill
```

## Công cụ & kiểm chứng

```bash
# chấm điểm một case eval
python3 scripts/score.py evals/cases/gpui-before.json
python3 scripts/score.py evals/cases/gpui-after.json

# tổng kết dự đoán chưa đo + bài học trong memory
python3 scripts/evolve.py memory/decisions.jsonl

# sinh lại dashboard report.html từ evals/ + memory/
python3 scripts/visualize.py

# kiểm tra repo theo Agent Skills spec + chuẩn plugin Claude Code
python3 scripts/validate.py --strict
```

- `scripts/validate.py --strict`: kiểm tra frontmatter từng `SKILL.md` (name khớp thư mục, description ≤ 1024 ký tự, metadata string→string, file tham chiếu tồn tại…), manifest `.claude-plugin/plugin.json` + `marketplace.json`, hook, JSON của evals, `memory/decisions.jsonl`, và đồng bộ bản copy trong `skills/*/assets|references` với `mindset/` + `templates/`.
- CI (`.github/workflows/ci.yml`) chạy validator, `skills-ref validate` chính thức của Agent Skills, smoke test các script và test `install.sh` / `init.py`.
- Dashboard tĩnh tự sinh tại [`report.html`](report.html), xuất bản qua GitHub Pages.

## Cấu trúc repo

```text
AGENTS.md                  # luật luôn bật, <150 dòng, agent đọc mỗi session
mindset/                   # 12 nguyên lý + council + decision engine + anti-patterns
skills/                    # 10 Agent Skills chuẩn mở
  <name>/SKILL.md
  council-review/{references,assets}/
  working-backwards/assets/
memory/                    # decisions.jsonl, lessons.md, experiments.md
templates/                 # PRFAQ, SPEC, DECISION, EXPERIMENT
evals/                     # rubric 7 trục + 4 case + experiment.json
scripts/                   # init.py, score.py, evolve.py, visualize.py, validate.py
examples/demo-run.md       # ý tưởng mơ hồ → quyết định top1%
.claude-plugin/            # plugin.json + marketplace.json (Claude Code)
hooks/hooks.json           # SessionStart nạp AGENTS.md khi dùng plugin
docs/index.html            # landing page GitHub Pages
install.sh                 # cài vào project (local hoặc curl | bash)
```

## Chuẩn & tài liệu tham chiếu

- [Agent Skills specification](https://agentskills.io/specification) — định dạng `SKILL.md`, progressive disclosure, `skills-ref validate`.
- [Claude Code plugins](https://code.claude.com/docs/en/plugins) · [plugin manifest](https://code.claude.com/docs/en/plugins-reference) · [marketplaces](https://code.claude.com/docs/en/plugins/marketplace-reference) · [hooks](https://code.claude.com/docs/en/hooks).
- [AGENTS.md](https://agents.md/) — file luật chung cho coding agents.
- [OpenCode skills](https://opencode.ai/docs/skills/) — tự phát hiện `.opencode/skills`, `.agents/skills`, `.claude/skills`.

## Đóng góp & giấy phép

- Muốn thêm/sửa skill: đọc [CONTRIBUTING.md](CONTRIBUTING.md), chạy `python3 scripts/validate.py --strict` trước khi mở PR.
- Giấy phép: [MIT](LICENSE).
- Các framework trong `mindset/` là framework công khai của những người làm sản phẩm được ghi nguồn; repo không đóng vai hay phát ngôn thay họ.

# Contributing

Cảm ơn bạn muốn đóng góp cho **TOP1% Builder Mind**. Mục tiêu của repo là giữ bộ skill **ngắn, đo được, đúng chuẩn Agent Skills** và không phình context.

## Nguyên tắc

1. **Đúng Agent Skills spec** — mỗi skill là `skills/<name>/SKILL.md`:
   - `name`: lowercase kebab-case, ≤ 64 ký tự, trùng tên thư mục.
   - `description`: ≤ 1024 ký tự, nói rõ *làm gì* và *khi nào dùng* (kèm từ khoá tiếng Anh nếu hợp lý).
   - `license: MIT`, `metadata.author`, `metadata.version` (string).
   - Thân bài < 500 dòng; tài nguyên để trong `references/` (tài liệu đọc thêm) hoặc `assets/` (template), tham chiếu bằng đường dẫn tương đối.
2. **Không phình context** — `AGENTS.md` < 150 dòng. Quy trình dài đưa vào skill, không nhét vào `AGENTS.md`.
3. **Mỗi luật phải chấm được** — thêm nguyên lý mới thì thêm tiêu chí vào `evals/rubric.md` hoặc case vào `evals/cases/`.
4. **Dữ liệu thật** — sửa mindset/skill vì mẫu sai lặp lại ≥ 2 lần và có số đo trong `memory/decisions.jsonl`, không sửa theo cảm giác.
5. **Đồng bộ bản copy** — nếu sửa `mindset/council.md`, `templates/DECISION.md`, `templates/PRFAQ.md`, `templates/SPEC.md` thì cập nhật luôn bản trong `skills/*/references|assets/` (validator sẽ báo lỗi nếu lệch).
6. **Minh bạch eval** — không xoá caveat "điểm rubric, không phải LLM judge" khi sửa `report.html` / tài liệu.

## Quy trình kiểm tra trước khi gửi PR

```bash
python3 scripts/validate.py --strict
python3 scripts/score.py evals/cases/gpui-before.json
python3 scripts/score.py evals/cases/gpui-after.json
python3 scripts/evolve.py memory/decisions.jsonl
python3 scripts/visualize.py      # nếu đổi evals/ hoặc memory/
bash -n install.sh
```

Nếu đã cài `skills-ref` (xem [agentskills/skills-ref](https://github.com/agentskills/agentskills/tree/main/skills-ref)):

```bash
for d in skills/*/; do skills-ref validate "$d"; done
```

CI sẽ chạy lại toàn bộ các bước trên cùng smoke test cho `install.sh` và `scripts/init.py`.

## Quy ước commit / PR

- Commit nhỏ, rõ mục đích (ví dụ: `feat(skill): add pricing experiment threshold`, `docs: clarify plugin install`).
- PR mô tả: vấn đề → thay đổi → cách kiểm chứng.
- Nếu đổi hành vi skill, cập nhật `evals/cases/` hoặc thêm case trước/sau tương ứng.
- Nếu đổi phiên bản plugin, cập nhật đồng thời `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, metadata trong `skills/*/SKILL.md` (nếu cần) và `CHANGELOG.md`.

## Thêm một skill mới

```text
skills/<ten-skill>/
├── SKILL.md
├── references/   # tuỳ chọn
└── assets/       # tuỳ chọn
```

1. Tạo `SKILL.md` theo mẫu các skill hiện có (Khi nào dùng / Quy trình / Tiêu chuẩn xong).
2. Chạy `python3 scripts/validate.py --strict`.
3. Cập nhật bảng skill trong `README.md` + `README.en.md` và số skill trong `.claude-plugin/plugin.json` (`metadata.skills`) nếu cần.
4. Thêm case eval nếu skill mới thay đổi hành vi agent.

## Báo lỗi

Mở issue kèm: hành vi agent quan sát được, brief đã dùng, kỳ vọng theo skill nào. Không đăng thông tin cá nhân hay dữ liệu người dùng thật khi chưa ẩn danh.

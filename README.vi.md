# SkillForge

**SkillForge là registry mở, validator và bộ công cụ CI đặt an toàn lên hàng đầu
cho Agent Skills (`SKILL.md`) và công cụ MCP — để bất kỳ ai cũng có thể xuất bản,
kiểm định và tái sử dụng năng lực của agent mà không phải tin mù quáng vào một
file prompt lạ.**

[English](README.md) · [Đặc tả manifest](docs/manifest-spec.md) ·
[Đóng góp](CONTRIBUTING.md)

## Vấn đề

Agent Skills đang lan khắp mọi coding agent — Codex, Qoder, Claude, Gemini đều
nạp các file năng lực kiểu `SKILL.md`. Nhưng chưa có lớp kiểm chứng mở nào. Một
skill tải về có thể lặng lẽ chứa prompt injection, lệnh phá hoại, bước rò rỉ
secret, hoặc chỉ chạy đúng trên một agent duy nhất. Hiện nay cài skill là hành
động đặt niềm tin; SkillForge biến nó thành hành động kiểm chứng.

## SkillForge gồm

1. **Đặc tả manifest** — schema mở: tên, version, quyền khai báo
   (filesystem / network / shell), agent tương thích, license, nguồn gốc.
2. **Validator CLI + GitHub Action** — kiểm tra cấu trúc, frontmatter, manifest
   và quét an toàn mọi file. Python stdlib thuần, không dependency.
3. **Eval harness** *(lộ trình)* — golden-task tests chấm skill theo rubric.
4. **Registry mở** — index tĩnh, không tài khoản, không tracking.
5. **Bộ skill hạt giống** — skill thật, đang dùng trong workflow production,
   mỗi skill có manifest và qua validator trong CI.

## Bắt đầu nhanh

```bash
git clone https://github.com/anonyloveme/skillforge.git
cd skillforge
python3 tools/skillforge_validate.py skills/*
python3 -m unittest discover -s tests -v
```

## Lộ trình 90 ngày (mục tiêu, không phải thành tích)

- Tuần 1–2: MVP public — manifest spec v0.1, validator, GitHub Action,
  10 skill hạt giống, docs EN/VI. *(bản phát hành này)*
- Tuần 3–6: registry site + tìm kiếm + badge; eval harness v1;
  mục tiêu 30 skill được index, 10 contributor ngoài đầu tiên.
- Tuần 7–12: báo cáo tương thích chéo agent; security rules từ cộng đồng;
  mục tiêu 100 skill, 20 contributor.
- Duy trì: release hàng tuần, triage issue/PR trong 72 giờ.

## Đóng góp & giấy phép

Xem [CONTRIBUTING.md](CONTRIBUTING.md). SkillForge dùng giấy phép MIT; từng
skill hạt giống giữ license/tác giả ghi trong thư mục và manifest của nó.

<p align="center"><img src="images/banner-vi.png" alt="HiTechCloud cho OpenAI Codex"></p>

# Showcase: HiTechCloud cho OpenAI Codex

[English](SHOWCASE.md) · **Tiếng Việt** · [Về README](../../README.vi.md)

Plugin và marketplace Codex để làm việc với tài khoản HiTechCloud.

Tải về: [PowerPoint](hitechcloud-codex-vi.pptx) · [PDF](hitechcloud-codex-vi.pdf)

## Phiên Codex khác đi thế nào

| Trước đây | Với dự án này |
| --- | --- |
| Codex viết mã mà không biết hạ tầng của bạn có gì | Codex tra được dịch vụ, vùng DNS và tên miền của bạn |
| Token bị ghi vào config.toml | Đăng nhập OAuth, hoặc token đọc từ biến môi trường |
| Dự án nào cũng phải viết lại quy tắc an toàn | Một mẫu AGENTS.md để dán vào các dự án |

## Plugin thêm gì cho Codex

<img src="images/features-vi.png" alt="Marketplace trong repo; Máy chủ MCP; 52 skill; Mẫu AGENTS.md; Trình cài an toàn; Ví dụ AI Hub">

## Từ cài đặt đến việc đầu tiên

<img src="images/flow-vi.png" alt="Thêm marketplace → Cài plugin → Đăng nhập → Giao việc">

## Trong repo có gì

| Thành phần | Nhiệm vụ |
| --- | --- |
| .agents/plugins/marketplace.json | Marketplace liệt kê plugin |
| plugins/hitechcloud | plugin.json, mcp.json, skill và hình ảnh |
| templates/AGENTS.md | Quy tắc để dán vào dự án |
| examples/config.toml | Chỉ MCP, chế độ token và thiết lập AI Hub |
| scripts/install.sh | Thêm máy chủ MCP vào config.toml |

## Ba lệnh để bắt đầu

1. Thêm marketplace và cài plugin
2. Chạy codex mcp login hitechcloud
3. Mở phiên mới và hỏi về hoá đơn chưa trả

```bash
codex plugin marketplace add hitechcloudvn/hitechcloud-codex
codex plugin add hitechcloud@hitechcloud
codex mcp login hitechcloud

# MCP server only, from a clone
scripts/install.sh --read-only

# CI: token from the environment
scripts/install.sh --token-env HITECHCLOUD_TOKEN
```

## Điều cần biết

- **Máy từ xa.** Dùng --no-browser rồi dán địa chỉ callback trở lại terminal
- **Thao tác tốn tiền cần bạn đồng ý.** Máy chủ từ chối nếu thiếu confirm: true, skill dặn Codex không tự đặt
- **ChatGPT web dùng repo khác.** Với chatgpt.com, dùng repo hitechcloud-chatgpt

## Xem trước bài giới thiệu

[<img src="images/deck-vi.png" alt="Xem trước bài giới thiệu">](hitechcloud-codex-vi.pdf)

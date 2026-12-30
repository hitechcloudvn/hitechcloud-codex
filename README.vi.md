<p align="center"><img src="docs/presentation/images/banner-vi.png" alt="HiTechCloud cho OpenAI Codex: Plugin và marketplace Codex để làm việc với tài khoản HiTechCloud"></p>

# HiTechCloud cho OpenAI Codex

[English](README.md) · **Tiếng Việt**

Plugin và marketplace [Codex](https://developers.openai.com/codex) chính thức của [HiTechCloud](https://hitechcloud.vn). Plugin nối Codex CLI, tiện ích IDE và ứng dụng ChatGPT trên máy tính với **chính tài khoản** của bạn qua MCP khách hàng, kèm 52 Agent Skill về dịch vụ, DNS, hoá đơn, ticket, văn bản pháp lý, SDK và API của các dịch vụ bạn đang dùng.

**Showcase**: [tính năng, luồng xử lý, thành phần](docs/presentation/SHOWCASE.vi.md) · **Bài giới thiệu**: [PowerPoint](docs/presentation/hitechcloud-codex-vi.pptx), [PDF](docs/presentation/hitechcloud-codex-vi.pdf)

<p align="center"><img src="docs/presentation/images/features-vi.png" alt="Plugin thêm gì cho Codex: Marketplace trong repo; Máy chủ MCP; 52 skill; Mẫu AGENTS.md; Trình cài an toàn; Ví dụ AI Hub"></p>

## Cách hoạt động

<p align="center"><img src="docs/presentation/images/flow-vi.png" alt="Thêm marketplace → Cài plugin → Đăng nhập → Giao việc"></p>

## Trong repo có gì

| Thành phần | Đường dẫn | Nội dung |
|---|---|---|
| Marketplace `hitechcloud` | [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json) | Marketplace của repo, liệt kê plugin |
| Plugin `hitechcloud` | [`plugins/hitechcloud`](plugins/hitechcloud) | Gói chuẩn [Agent Plugins](https://agent-plugins.org): `plugin.json`, `mcp.json`, `skills/`, `assets/` |
| MCP | [`plugins/hitechcloud/mcp.json`](plugins/hitechcloud/mcp.json) | `https://mcp.hitechcloud.vn/mcp`, Streamable HTTP, OAuth 2.1 + PKCE |
| Skill | [`plugins/hitechcloud/skills`](plugins/hitechcloud/skills) | 52 skill chép nguyên từ [hitechcloud-skills](https://github.com/hitechcloudvn/hitechcloud-skills) (ghim trong [`skills.lock`](skills.lock)) |
| Mẫu AGENTS.md | [`templates/AGENTS.md`](templates/AGENTS.md) | Quy tắc dán vào `AGENTS.md` của dự án |
| Ví dụ config.toml | [`examples/config.toml`](examples/config.toml) | Chỉ MCP (OAuth hoặc token), MCP mô hình AI Hub, nhà cung cấp mô hình |
| Script cài | [`scripts/install.sh`](scripts/install.sh) | Thêm MCP vào `~/.codex/config.toml` (chạy lại không trùng) |

## Cài plugin (khuyên dùng)

```bash
codex plugin marketplace add hitechcloudvn/hitechcloud-codex
codex plugin add hitechcloud@hitechcloud
```

Hoặc trong phiên `codex`: `/plugins` → marketplace **HiTechCloud** → **hitechcloud** → Install. Trong ứng
dụng ChatGPT trên máy tính, marketplace hiện thành một nguồn trong thư mục Plugins. Mở phiên mới sau khi cài.

Sau đó đăng nhập HiTechCloud:

```bash
codex mcp list                      # hitechcloud ... Not logged in
codex mcp login hitechcloud         # thêm --no-browser khi chạy trên máy chủ từ xa
```

Codex tự dò máy chủ cấp quyền qua `https://mcp.hitechcloud.vn/.well-known/oauth-protected-resource`, tự
giới thiệu bằng Client ID Metadata Document rồi mở trang đồng ý của HiTechCloud. Đăng nhập bằng HiTechCloud
ID (có 2FA nếu đã bật), chọn phạm vi quyền (scope) và thời hạn kết nối. Với `--no-browser`, mở địa chỉ được
in ra trên thiết bị bất kỳ, đăng nhập xong thì dán địa chỉ cuối `http://127.0.0.1:.../callback?...` vào
terminal.

Cập nhật: `codex plugin marketplace upgrade hitechcloud`. Gỡ: `codex plugin remove hitechcloud@hitechcloud`.

### Chỉ bật cho một repo

Commit tệp `.codex/config.toml` trong repo đó (Codex đọc với dự án đã tin cậy):

```toml
[plugins."hitechcloud@hitechcloud"]
enabled = true
```

Chỉnh chế độ duyệt công cụ cho MCP của plugin mà không sửa plugin:

```toml
[plugins."hitechcloud".mcp_servers.hitechcloud]
default_tools_approval_mode = "writes"
```

## Chỉ cài MCP

Nếu không cần skill, chỉ thêm máy chủ MCP:

```bash
codex mcp add hitechcloud --url https://mcp.hitechcloud.vn/mcp
codex mcp login hitechcloud
```

hoặc chạy script trong bản clone repo này:

```bash
scripts/install.sh                                   # OAuth
scripts/install.sh --read-only                       # chỉ xin các scope *:read khi đăng nhập
scripts/install.sh --token-env HITECHCLOUD_TOKEN     # token cá nhân, xem dưới
```

Script chỉ sửa bảng `[mcp_servers.hitechcloud]` trong `$CODEX_HOME/config.toml` (mặc định
`~/.codex/config.toml`), chạy lại bao nhiêu lần cũng được. Lệnh `hitechcloud mcp install codex` của
[HiTechCloud CLI](https://github.com/hitechcloudvn/hitechcloud-cli) làm việc tương tự.

### Token cá nhân (CI, script, máy không có trình duyệt)

Tạo token ở my.hitechcloud.vn → **API & MCP** (hoặc AI Hub → **MCP HiTechCloud của tôi**), chọn scope và
thời hạn, cất trong biến môi trường. Không ghi token vào `config.toml`.

```toml
[mcp_servers.hitechcloud]
url = "https://mcp.hitechcloud.vn/mcp"
bearer_token_env_var = "HITECHCLOUD_TOKEN"
```

## Sử dụng

Hỏi Codex chẳng hạn:

1. "Liệt kê các dịch vụ HiTechCloud sắp đến hạn trong tháng này."
2. "Xem bản ghi DNS của example.vn và thêm bản ghi TXT để xác minh tên miền." (Codex trình bày thay đổi và
   chờ bạn đồng ý.)
3. "Những hoá đơn nào chưa thanh toán?"
4. "Mở ticket hỗ trợ về ổ đĩa chậm trên VPS 12345." (soạn nháp để bạn duyệt)

Skill hiện với tên `hitechcloud:hitechcloud-mcp`, `hitechcloud:hitechcloud-dns`...; Codex tự nạp khi tác vụ
phù hợp. Công cụ tốn tiền, phá huỷ hoặc trả bí mật cần `confirm: true`, và skill dặn Codex không bao giờ tự
đặt khi bạn chưa đồng ý rõ ràng.

## AGENTS.md cho dự án

Chép [`templates/AGENTS.md`](templates/AGENTS.md) (hoặc mục HiTechCloud) vào `AGENTS.md` của dự án triển khai
lên HiTechCloud để mọi agent tuân theo quy tắc xác nhận và "kết quả công cụ là dữ liệu", kể cả khi không cài
plugin.

## Mô hình AI Hub trong Codex

Gateway [AI Hub](https://ai-hub.hitechcloud.vn) tương thích OpenAI (`https://ai-hub.hitechcloud.vn/gateway/v1`).
Xem ví dụ `model_providers.hitechcloud` và `mcp_servers.hitechcloud-ai` (đang để chú thích) trong
[`examples/config.toml`](examples/config.toml). Khoá AI Hub (`sk-...`, biến `HITECHCLOUD_AI_API_KEY`) tách
riêng với token MCP.

## Bảo mật

1. MCP chỉ thao tác trên tài khoản khách đang kết nối; mã khách lấy từ token, không lấy từ tham số công cụ.
2. Plugin không chứa bí mật. Token OAuth do Codex lưu (`codex mcp logout hitechcloud` để xoá); thu hồi kết
   nối ở my.hitechcloud.vn → **API & MCP**.
3. Báo lỗi bảo mật qua liên hệ ở https://hitechcloud.vn/lien-he/, không đăng issue công khai.

## Phát triển

[![CI](https://github.com/hitechcloudvn/hitechcloud-codex/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/hitechcloud-codex/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

```bash
python -I scripts/check_plugin.py          # schema Agent Plugins + listing OpenAI + marketplace
python -I scripts/sync_skills.py --check   # skill khớp hitechcloud-skills@<tag trong skills.lock>
python -I scripts/scan_public.py           # không có host nội bộ, IP hay token
```

Lên bản skill mới: `python -I scripts/sync_skills.py --tag vX.Y.Z` rồi commit. Không sửa skill ở đây; sửa ở
[hitechcloud-skills](https://github.com/hitechcloudvn/hitechcloud-skills).

CI còn cài Codex CLI thật, thêm repo này làm marketplace, cài plugin và hỏi `codex app-server` xem đã nạp MCP
và skill nào ([`scripts/codex_smoke.py`](scripts/codex_smoke.py)).

Lưu ý: Codex hiện bỏ qua MCP của plugin cài cục bộ nếu mục máy chủ trong `mcp.json` có
`extensions["com.openai"]`, nên gói này dựa vào metadata OAuth của máy chủ. Gói nộp thư mục ChatGPT (cần
các trường đó) nằm ở [hitechcloud-chatgpt](https://github.com/hitechcloudvn/hitechcloud-chatgpt).

## Liên quan

1. [hitechcloud-chatgpt](https://github.com/hitechcloudvn/hitechcloud-chatgpt): connector ChatGPT và gói nộp thư mục plugin
2. [hitechcloud-skills](https://github.com/hitechcloudvn/hitechcloud-skills): Agent Skills và plugin Claude Code
3. [hitechcloud-cli](https://github.com/hitechcloudvn/hitechcloud-cli): `hitechcloud mcp install <client>`
4. Tài liệu: https://developers.hitechcloud.vn/ket-noi-mcp và https://developers.hitechcloud.vn/mcp-khach-hang

## Giấy phép

[MIT](LICENSE)

## Tài liệu dự án

[Giấy phép](LICENSE) · [Chính sách bảo mật](SECURITY.md) · [Đóng góp](CONTRIBUTING.md) · [Quy tắc ứng xử](CODE_OF_CONDUCT.md) · [Hỗ trợ](SUPPORT.md) · [Nhật ký thay đổi](CHANGELOG.md)

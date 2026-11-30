# Bài học: Tổng hợp GitHub Tech Radar (30/11/2026) — REA 7.0, RTK 1.3, AG-UI 1.0 & Bộ nhớ Phiên Bền vững

- **Ngày ghi nhận**: 30/11/2026
- **Phạm vi**: Hệ sinh thái công cụ AI Agent, dịch ngược (`rea`), chưng cất log (`huynex-distill`), giao diện web (`lenis`, `maplibre-gl`) và kiến trúc bộ nhớ ADOS.
- **Nguồn**: Quét trực tiếp upstream trên GitHub ngày 30/11/2026 (`morluto/rea v7.0.0`, `rtk-ai/rtk v1.3.0`, `darkroomengineering/lenis v1.3.29`, `maplibre/maplibre-gl-js v6.20.0`) và các repo GitHub Trending (`thedotmack/claude-mem`, `ag-ui-protocol/ag-ui v1.0`, `elementalsouls/Claude-BugHunter`, `pingdotgg/t3code`).

---

## 1. Tinh hoa cần đồng hóa từ các Upstream trọng điểm

### 1.1. `morluto/rea` (`rea-agents-7.0.0`) — Chống tràn Context & So sánh Release theo Digest
- **Compact Answer + Paginated Evidence:** Khi phân tích nhị phân/tệp lớn, MCP tool chỉ trả phần kết luận ngắn gọn vào luồng hội thoại chính của agent, còn toàn bộ bằng chứng chi tiết (`Evidence`) được giữ tách riêng để phân trang khi cần — kể cả quan sát một phần từ lời gọi lỗi.
- **Bounded File Reads & Indexing Reuse:** Đọc tệp có giới hạn kích thước rõ ràng ngay từ đầu để CLI/MCP khởi động nhẹ, tránh nạp mù dữ liệu làm phình context.
- **Content-Digest Directory Diffing:** So sánh trực tiếp hai thư mục phát hành dựa trên mã băm nội dung có phiên bản (`inspect_artifact` / `compare_artifacts`) để chỉ ra chính xác thành phần thay đổi.

### 1.2. `rtk-ai/rtk` (`v1.3.0`) — Giữ Đuôi Lỗi Build & Bảo vệ Dữ liệu Không phải Văn bản
- **Build-Tail Preservation (`make`/build runner):** Các trình biên dịch và build tool luôn in nguyên nhân lỗi thật ở **phần cuối luồng output**. Khi chưng cất log build dài, bắt buộc giữ lại đoạn đuôi cuối cùng thay vì chỉ lọc theo từ khóa đơn lẻ.
- **Non-Text Pass-Through Guard:** Không chuyển hướng (shunt) nhầm các tệp nhị phân, ảnh hoặc PDF qua bộ lọc text.
- **Per-Invocation Recall & Windows Parity:** Đo tỷ lệ giữ thông tin (recall) theo từng lần gọi và xử lý nhất quán đường dẫn ổ đĩa Windows + mã thoát tín hiệu MSYS (`128 + signal`).

### 1.3. Frontend & Bản đồ (`lenis v1.3.29`, `maplibre-gl v6.20.0`)
- **`lenis v1.3.29`:** Hỗ trợ `allowNestedScroll: 'smooth'` cho các ngăn kéo/khung cuộn lồng nhau và sửa dứt điểm lỗi kẹt trạng thái `isScrolling` / `lenis-scrolling`.
- **`maplibre-gl v6.20.0`:** Vá lỗi sự kiện click/tap không kích hoạt trên iOS do `preventDefault`, sửa lỗi vỡ hình `vertical-perspective` ở mức zoom > 16 và tối ưu tra cứu shader không cấp phát key string.

---

## 2. Xu hướng kiến trúc đáng học từ GitHub Trending

1. **Bộ nhớ phiên tiến thoái (`thedotmack/claude-mem`):** Thay vì nhồi lịch sử chat thô vào phiên mới, chắt lọc ngữ cảnh theo từng dự án thành lớp nhớ gọn nhẹ và truy hồi đúng phần liên quan — bổ sung trực tiếp cho hướng thiết kế ADOS Local Brain.
2. **Giao thức Agent ↔ UI chuẩn hóa (`ag-ui-protocol/ag-ui v1.0`):** Định nghĩa chuẩn mở để stream trạng thái suy luận, tool call và cổng phê duyệt (human-in-the-loop) từ agent xuống giao diện React/Next.js.
3. **Săn lỗi bảo mật dựa trên bằng chứng (`elementalsouls/Claude-BugHunter`):** Mọi cảnh báo bảo mật phải gắn với ranh giới tin cậy (trust boundary) bị vượt qua và bằng chứng tái lập tối thiểu trong sandbox, loại bỏ cảnh báo chung chung.

---

## 3. Liên kết áp dụng trong hệ sinh thái
- Nâng cấp công cụ chưng cất log tại `{{WORKSPACE_ROOT}}/06-cong-cu/huynex-distill` (bảo toàn phần cuối build log).
- Đồng bộ phiên bản theo dõi tại `{{WORKSPACE_ROOT}}/00-tru-so/ADOS/governance/brain/references/upstream-radar.json`.
- Nâng cấp `rea` lên `7.0.0` và cập nhật `lenis`/`maplibre-gl` tại các dự án frontend đang hoạt động.

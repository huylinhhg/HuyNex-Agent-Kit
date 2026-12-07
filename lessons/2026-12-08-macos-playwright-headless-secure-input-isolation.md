# Bài học: Cô lập `Secure Event Input` của Playwright Headless Chromium trên macOS

- **Ngày ghi nhận**: 08/12/2026
- **Phạm vi**: Môi trường phát triển macOS chạy kiểm thử E2E bằng Playwright/Chromium khi dùng song song bộ gõ tiếng Việt (ví dụ MKey) và thiết bị xác thực sinh trắc học/token ngoài theo dõi ô mật khẩu (ví dụ tinyTouch).
- **Trạng thái**: Đã xác minh nguyên nhân gốc ở tầng Carbon/Chromium và đóng gói giải pháp tự động qua `bin/huynex-playwright-safe-setup`.

---

## 1. Hiện tượng & Nguyên nhân gốc

Khi AI Coding Agent hoặc lập trình viên chạy kiểm thử Playwright E2E trên macOS có thao tác điền vào `<input type="password">`:
- Bộ gõ tiếng Việt báo lỗi **"Secure Input đang chặn bộ gõ"** và mất khả năng gõ tiếng Việt có dấu trên toàn máy.
- Các tiện ích theo dõi trạng thái nhập mật khẩu hệ thống (như `PromptLedMonitor` của thiết bị xác thực vân tay ngoài) đồng thời kích hoạt đèn/cảnh báo nhập mật khẩu dù người dùng chỉ đang làm việc trong IDE.

**Nguyên nhân kỹ thuật:**
1. Trên macOS, lớp `RenderWidgetHostViewMac::SetTextInputActive()` của Chromium khởi tạo `ui::ScopedPasswordInputEnabler` mỗi khi một phần tử `TEXT_INPUT_TYPE_PASSWORD` được focus, gọi trực tiếp API Carbon `EnableSecureEventInput()`.
2. Cờ `IsSecureEventInputEnabled()` là trạng thái toàn phiên (session-wide) của WindowServer.
3. Thử nghiệm thực tế cho thấy **cả `/Applications/Google Chrome.app` (`--headless`) lẫn bản tối giản `chrome-headless-shell` của Playwright** đều link `Carbon.framework` và gọi `_EnableSecureEventInput` ngay khi chạy `.click()` / `.fill()` vào `<input type="password">` — kể cả khi đã bật các cờ `--use-mock-keychain`, `--password-store=basic` hay `--headless=old`.

---

## 2. Điểm dễ đánh lừa khi chẩn đoán

Khi tra cứu bằng `ioreg -l -w 0 | grep SecureInput`, giá trị `kCGSSessionSecureInputPID` thường **trỏ nhầm sang PID của một ứng dụng GUI đang mở hoặc vừa foreground** (trình duyệt, app chat, IDE hoặc Passwords) vì tiến trình Chromium headless không sở hữu cửa sổ foreground trên WindowServer.

Cách xác định chính xác:
- Dùng `ctypes` kiểm tra `Carbon.IsSecureEventInputEnabled()` tại từng bước `BEFORE`, `AFTER_GOTO`, `AFTER_PASS_CLICK`, `AFTER_PASS_FILL`, `AFTER_CLOSE` của kịch bản Playwright tối giản trên một form local `http://127.0.0.1` chứa `<input type="password">`.

---

## 3. Kiến trúc khắc phục cô lập (Zero-Regression Security)

Không tắt Secure Input toàn hệ thống và không chỉnh sửa các ứng dụng desktop thật (Google Chrome, Safari, IDE, ứng dụng mật khẩu), để bảo toàn 100% cơ chế chống keylogger khi người dùng nhập mật khẩu thật:

1. **Dylib interposer cô lập (`$HOME/.local/lib/playwright-safe/libpw_no_secure_input.dylib`):**
   - Dùng cơ chế `__DATA,__interpose` của dyld trên macOS để thay thế cặp hàm `EnableSecureEventInput` / `DisableSecureEventInput` bằng hàm trả về `0` (`noErr`).
2. **Wrapper riêng cho Playwright (`$HOME/.local/bin/playwright-chrome-headless`):**
   - Tự động chọn phiên bản `chrome-headless-shell` mới nhất trong `$HOME/Library/Caches/ms-playwright/` (lưu ý `chrome-headless-shell` ký `adhoc`, không bật hardened runtime nên nạp `DYLD_INSERT_LIBRARIES` an toàn).
   - Chỉ gán `DYLD_INSERT_LIBRARIES` ngay trước lệnh `exec "$BIN" "$@"` bên trong tiến trình headless của Playwright; **tuyệt đối không xuất `DYLD_INSERT_LIBRARIES` ra shell toàn cục**.
3. **Kích hoạt qua biến môi trường chuẩn của Playwright (`$HOME/.zshenv`):**
   - Xuất `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH="$HOME/.local/bin/playwright-chrome-headless"` trong block được quản lý của `~/.zshenv` (nạp cho cả interactive shell lẫn non-interactive `zsh -c` mà các AI Agent sử dụng).

---

## 4. Triển khai & Lưu ý cấu hình dự án

- **Cài đặt trên máy Mac mới:**
  ```bash
  ./bin/huynex-playwright-safe-setup --install
  ./bin/huynex-playwright-safe-setup --check
  ```
  *(Đảm bảo đã cài binary headless shell qua `npx playwright install chromium-headless-shell`.)*
- **Gỡ cài đặt sạch sẽ:**
  ```bash
  ./bin/huynex-playwright-safe-setup --uninstall
  ```
- **Lưu ý trong `playwright.config.ts`:**
  - Nên tôn trọng `process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` hoặc dùng `chromium` mặc định của Playwright.
  - Tránh ghi cứng `channel: "chrome"` trong cấu hình Playwright dùng chung đa máy, vì `channel: "chrome"` ép Playwright khởi chạy Google Chrome desktop đầy đủ và bỏ qua biến môi trường `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH`.

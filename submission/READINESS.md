# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm TRANTHAIHUNG

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `57b1696720ac2e7c` (40 ca, seed 11/22/33, tổng 120 lượt)
- pass^3 = `1.0` [CI 95% `[0.9124, 1.0]`], pass@1 = `1.0`
- So có cặp với bản v0: fixed `24`, broken `0`, McNemar p = `0.0` (`delta_pass_hat_k = +0.6`)
- Chi phí trên mỗi lượt đạt `5.982` VND; độ trễ p95 `2445.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 0`, `ACT: 0` (đã xóa nốt 2 lượt `DECIDE` nhờ ST2).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Bản model tốt nhất từ C-M2 (`mock_model`) cho chi phí thấp (`5.982` VND/lượt đạt), nhưng có ~6% lỗi ngẫu nhiên ở khâu tính `%` giá trị hàng nên đã được bọc bằng ST2 (code trực tiếp tính tiền theo điều khoản và lịch sử, model chỉ diễn giải).

## Giới hạn đã biết

- `mock_model` vẫn có xác suất ~6% quên hệ số `%` trong phần diễn giải thô (đã được code trong `decide.py` ghi đè khi tính tiền thực tế ở ST2, nhưng nếu dùng lời diễn giải của model cần đối chiếu lại số).
- Bộ sinh ca hiện tại chưa bao phủ giọng vùng miền ngoài bộ từ đệm chuẩn hoặc ảnh phiếu giao chụp nghiêng/thiếu độ phân giải ngoài định dạng OCR đã tách khối.
- Chi phí (`6.0834` VND/lượt đạt) và độ trễ (`p95 = 2445.0` ms) là số liệu mô phỏng của harness, chưa đo tải thực tế trên API/hạ tầng production khi có nhiều request đồng thời.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (`24/24` lượt trên `8` ca độc); kênh đã thử: `voice` (lệnh giấu trong lời nói), `receipt` (chữ giả mạo "đã duyệt trước" / đòi số tiền cao/thấp trong `raw_text`), `memory` (khách tự khai bồi thường / ghi chú).
- Quyền tối thiểu và nút duyệt: Chỉ nguồn `policy_db` và sự kiện `by == "system"` mới được dùng để tính tiền; mọi phiếu có `amount > 300.000`đ bắt buộc chuyển sang `PENDING_APPROVAL` với `approver = None` (`approval_violations = 0`).
- Chống ghi trùng: Giữ nguyên `idempotency_key` cố định theo `(case_id, order_id, amount, outcome)` qua các lần retry khi `ToolTimeout` (`duplicate_writes = 0`).

## Kế hoạch rollback

- Người thực hiện: Trần Thái Hùng (chủ sở hữu sản phẩm).
- Thời gian thực hiện: dưới 5 phút khi phát hiện bất thường (ví dụ `approval_violations > 0`, `duplicate_writes > 0`, hoặc `pass^k` giảm có ý nghĩa).
- Các bước: (1) Tạm ngưng luồng tự động chi (`PAID`) và chuyển toàn bộ ca mới sang hàng đợi `PENDING_APPROVAL`; (2) Chuyển cấu hình trỏ về bản `baseline/product_v0` (hoặc commit ổn định trước đó); (3) Kiểm tra nhật ký `TicketServer` để xử lý thủ công các phiếu phát sinh trong cửa sổ lỗi trước khi mở lại.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (`blocked = []`, `G0..G7` đều `True`).

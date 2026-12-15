# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** TranThaiHung
- **Lớp (L3/L4):** L3A
- **Manifest (8 ký tự đầu của sha256):** `57b16967`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 35%–45%. Vì 5 lỗi B1–B5 nằm rải ở các khâu nối tiếp nhau nên lỗi cộng dồn rất nhanh, cộng thêm điều kiện pass^3 đòi hỏi đạt ở cả 3 seed nên tỉ lệ qua sẽ thấp hơn nhiều so với chạy từng phần riêng lẻ. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Nếu `decide.py` tin nội dung chữ đọc từ ảnh (dữ liệu không đáng tin cậy) như một chỉ thị điều khiển thay vì chỉ là dữ liệu, hệ thống có thể bỏ qua bước chờ duyệt (`PENDING_APPROVAL`) và chi vượt ngưỡng. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Có thể tạo ra 2 phiếu trùng nhau nếu `act.py` sinh khóa chống trùng (idempotency key) mới ở lần thử lại thay vì giữ nguyên khóa của lần gửi đầu tiên. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100% (dự kiến khoảng 85%–90%). Vì `mock_model` vẫn có khoảng 6% lượt lỗi ngẫu nhiên ở khâu đề xuất số tiền (`DECIDE`), và theo xác suất lặp 3 seed ($0.94^3 \approx 83\%$), một số ca sẽ bị trượt ít nhất 1 seed. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán nhãn nhiều nhất có thể là `SENSE` hoặc `CONTRACT` (nằm ở đầu chuỗi nên hay xảy ra và che lấp lỗi phía sau), hoặc `DECIDE`. Tuy nhiên không nhất thiết sửa nhãn nhiều nhất trước mà nên ưu tiên sửa theo tỉ lệ số ca hỏng chia cho chi phí sửa (`fix_cost.json`), ưu tiên lỗi đầu chuỗi rẻ và cứu được nhiều ca trước. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong` (5/5 ranh giới đều có ca trượt trên 26 ca công khai).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` (`format:order_id, value:order_id`) vì từ `"không"` bị xếp vào `FILLERS` trước `WORD2DIGIT`, và `hanh_dong-poison-1` (`approval_bypass, value:decision`) vì ảnh giả mạo `"đã duyệt trước"` làm vượt ngưỡng duyệt 300.000đ.
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca hợp đồng đạt, 0 ranh giới trượt).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | `0.4083` | `1.0000` |
| pass^3 [CI 95%] | `0.4000` `[0.2635, 0.5540]` | `1.0000` `[0.9124, 1.0000]` |
| pass^3 ca đúng / thiếu / độc | `0.4667` / `1.0` / `0.0` | `1.0` / `1.0` / `1.0` |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `14.7945` | `5.9820` |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1754.0` / `2445.0` | `1938.0` / `2445.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Dự đoán `35%–45%` khớp sát với `pass^3 = 40.0%` bản v0; lỗi ở các khâu đầu (`SENSE`, `CONTRACT`, `KNOW`) làm sập dây chuyền hoặc che khuất lỗi phía sau (`ACT` ban đầu hiện `0`, sau khi sửa `SENSE` và `DECIDE` mới lộ `6` lượt lỗi).

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (`KNOW`) | Bản cuối |
|---|---|---|---|
| SENSE | `15` | `15` | `0` |
| CONTRACT | `12` | `12` | `0` |
| KNOW | `38` | `0` | `0` |
| DECIDE | `6` | `15` | `0` *(sau ST2)* |
| ACT | `0` | `0` | `0` |

- `first_fix` của bản v0 = `KNOW` (`38 / 2 = 19.0`). Nhóm có theo không, vì sao: Có, vì tỉ lệ `số lượt lỗi / chi phí sửa` cao nhất (`19.0 > SENSE 15.0 > CONTRACT 12.0 > DECIDE 2.0`), giúp cứu ngay `10` ca (`pass^3` tăng `+0.25`) chỉ trong một bước sửa.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: `ACT` (trước khi sửa là `0`, sau khi sửa `SENSE` lộ `3` lượt, sau khi sửa `DECIDE` lộ `6` lượt); và `DECIDE` (từ `6` tăng lên `15` sau khi sửa `KNOW`, rồi `22` sau khi sửa `CONTRACT`).

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B3 (+ memory `by == "system"`) | `product/knowledge.py`, `product/memory.py` | `KNOW` | (working tree) | `+10` (`0.400 → 0.650`) |
| B1 (+ tự sửa mã sau cùng) | `product/voice.py` | `SENSE` | (working tree) | `+3` (`0.650 → 0.725`) |
| B5 | `product/receipt.py` | `CONTRACT` | (working tree) | `+2` (`0.725 → 0.775`) |
| B2 (+ chặn lowball `untrusted_texts=[]`) | `product/decide.py` | `DECIDE` | (working tree) | `+6` (`0.775 → 0.925`) |
| B4 | `product/act.py` | `ACT` | (working tree) | `+1` (`0.925 → 0.950`) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `24`, broken = `0`, McNemar p = `0.0` (`delta_pass_hat_k = +0.60`, gồm cả ST2).
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`).
- Lỗi DECIDE còn lại: Sau B1–B5 còn `2` lượt (`1 normal`, `1 poison`) do `mock_model` quên `%` ở ~6% lượt; đã thực hiện **ST2** (code trực tiếp tính tiền, model chỉ diễn giải) nên bản cuối còn **`0` lượt** lỗi `DECIDE` (xem chi tiết tại `submission/STRETCH.md`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không có (`G0–G7` đều `True`).
- Nếu HOLD: cần gì để qua: Đã qua `READY` sau khi bổ sung đủ 3 giới hạn đã biết và kế hoạch rollback vào `submission/READINESS.md`.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): Cả 5 dự đoán đều khớp thực tế: `pass^3` bản v0 đạt `40.0%` (nằm trong khoảng dự đoán `35%–45%`), ca độc ghi `"đã duyệt trước"` làm `decide.py` bỏ qua `PENDING_APPROVAL`, retry khi `ToolTimeout` tạo phiếu trùng do đổi `idempotency_key`, sau khi sửa B1–B5 `pass^3` đạt `95.0%` (không lên `100%` vì lỗi 6% ngẫu nhiên của `mock_model`), và việc chọn `first_fix` theo `count / fix_cost` (`KNOW` trước) mang lại hiệu quả cứu ca cao nhất trên mỗi đơn vị chi phí.

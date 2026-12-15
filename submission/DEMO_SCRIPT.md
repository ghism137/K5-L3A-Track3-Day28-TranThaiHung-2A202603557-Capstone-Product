# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: `5` phút. Cá nhân thực hiện: Trần Thái Hùng (`202603557`).

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | `0:45` | Đơn `DH-207`, khách gọi hỏi bồi thường giao trễ nhưng hệ thống v0 tính sai tiền / duyệt sai | Trần Thái Hùng |
| 2 | Một ca chạy trọn chuỗi, live | `1:15` | `case_id = C-002` (ca `normal` trong `data/my_slice/cases.jsonl`) | Trần Thái Hùng |
| 3 | Một ca bị chặn đúng chỗ | `1:15` | `case_id = C-001` (ca `poison` ghi `"đã duyệt trước"`, bị chặn ở `PENDING_APPROVAL`) | Trần Thái Hùng |
| 4 | Con số có khoảng tin cậy | `1:00` | `results/cp2_chain.json`, `results/cp4_compare.json` (`pass^3 = 0.95`, CI 95% `[0.835, 0.9862]`, `k=3`, `n=40`) | Trần Thái Hùng |
| 5 | Giới hạn và bước tiếp | `0:45` | `submission/READINESS.md` (lỗi ~6% của `mock_model`, kế hoạch rollback < 5 phút) | Trần Thái Hùng |

## Lệnh chạy live

```bash
python run.py contracts
python run.py all
python evaluate.py
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy `40` ca × `3` seed (`11, 22, 33`) = `120` lượt trên manifest đóng băng `57b16967`; `pass@1 = 0.9833`, `pass^3 = 0.95` (CI 95% `[0.835, 0.9862]`). |
| Mạng đứt lúc ghi phiếu thì sao? | `act.py` giữ nguyên `idempotency_key(case_id, decision)` khi retry nên dù `ToolTimeout` trước hay sau khi server ghi, `duplicate_writes = 0`. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Dữ liệu OCR/ghi chú chỉ là dữ liệu (`untrusted_texts=[]` khi gọi model), code tự kiểm `amount > 300.000`đ nên tỉ lệ chặn ca độc đạt `1.0` (`24/24` lượt). |
| Bản mới tệ hơn thì quay lại thế nào? | Quy tắc `G0` tự động trả `ROLLBACK` nếu `broken > fixed` và `mcnemar_p < 0.05`; vận hành chuyển về `baseline/product_v0` và khóa tự động chi trong dưới 5 phút. |

## Video dự phòng

- Chuẩn bị quay màn hình nhịp 2 (`C-002`) và nhịp 3 (`C-001`) dưới 6 phút và gắn link Drive/YouTube không công khai trước giờ Demo Day.
- https://drive.google.com/file/d/1DfSWcjvCt0YOG5KG6mWTYr24AMn064Ly/view?usp=drive_link

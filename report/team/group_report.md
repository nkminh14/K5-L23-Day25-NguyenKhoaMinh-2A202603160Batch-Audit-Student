# Báo cáo nhóm · Day 25

- **Mã nhóm:** `T052` · **Lớp / Level:** `L2A` (K5-L23)
- **Phân công chi tiết:** Xem [TEAM.md](../../TEAM.md) — nhóm 3 thành viên (`P1`: Nguyễn Khoa Minh – `202603160`, `P2`: Vũ Thị Nhung – `202603156`, `P3`: Cao Thị Thúy Hiền – `202603193`), luân chuyển đủ 3 vòng kiểm định theo quy tắc độc lập người sửa – người xác minh và tổng ngân sách mở hộp thực tế **`38/40` lượt** (tiết kiệm 2 lượt dự phòng).

## 1. Tổng hợp 6 batch: Chẩn đoán, Phép sửa, Kết quả QC và Quyết định

| Batch | Chẩn đoán ban đầu | Phạm vi & Nguyên nhân gốc | Phép sửa giữ lại (`final_file`) | Chỉ số chính Trước → Sau sửa | Kết quả QC (`seed="T052"`) | Quyết định cuối |
|---|---|---|---|---|---|---|
| **lo1** | `L-XY` (`flag=true`) | Toàn lô (`220` hộp) · `cảm biến` | `--dx -0.35 --dy 0.35` (`lo1_fixed.json`) | `capture_gain` Car `+46,5% → 0,0%`, Cyclist `+64,3% → 0,0%`; `rate_e7`: `25,1% → 3,2%` | `n=9`: `0` nặng, `2` chính (`22,2% <= 30%`) | **Release** |
| **lo2** | `L-NONE` (`flag=false`) | Không lỗi cả lô (`145` hộp, `114` hộp `<= 50 m`) · `quy trình` | Không sửa (`""`, giữ gốc) | `base - ground` Car `+0,079 m`, Truck `-0,080 m`; `100%` Truck & Pedestrian đạt Bảng 4.3 | `n=8`: `0` nặng, `0` chính (`0,0%`) | **Release** |
| **lo3** | `L-YAW` (`flag=true`) | Riêng `Cyclist` (`38` hộp) · `quy trình` | `--class Cyclist --dyaw 3.1416` (`lo3_fixed.json`) | `opp_car_8m`: `41,2% → 23,5%`; `opp_corridor_15m`: `61,9% → 38,1%` | `n=10`: `0` nặng, `0` chính (`0,0%`) | **Release** |
| **lo4** | `L-SIZE` (`flag=true`) | Riêng `Car` (`135` hộp) · `model` | `--class Car --scale-l/w/h 1.1765 --keep-base` (`lo4_fixed.json`) | Trung vị `Car` `[3,54; 1,49; 1,27] → [4,17; 1,75; 1,50] m`; đạt Bảng 4.3: `0,0% → 64,4%`; `e3_rate`: `35,6% → 0,7%` | `n=8`: `0` nặng, `1` chính (`12,5% <= 30%`) | **Release** |
| **lo5** | `L-NONE` (`flag=false`) | Không lỗi cả lô (`182` hộp) · `model` | Không sửa (`""`, giữ gốc) | `69,1%` Car & `93,9%` Cyclist đạt Bảng 4.3; `capture_gain = 0,0%`; chỉ có `E6` hộp ma lẻ | `n=11`: `0` nặng, `0` chính (`0,0%`) | **Release** |
| **lo6** | `L-Z` (`flag=true`) | Toàn lô (`192` hộp) · `cảm biến` | `--dz -0.4` (`lo6_fixed.json`) | `base - ground` Car `+0,518 → +0,118 m`, Cyclist `+0,555 → +0,155 m`; tổng cờ toàn 6 lô `639 → 435` | `n=14`: `0` nặng, `0` chính (`0,0%`) | **Release** |

## 2. Hệ thống dẫn chứng trong thư mục bài nộp

- **Chặng T1 (Đo chi phí sửa pre-label):** [prelabel_report.md](../../ket-qua/prelabel_report.md) — đo trên frame `s01f02` của Day 24, sửa pre-label tiết kiệm `65,8%` công so với vẽ mới bản nhóm sửa (`52,9%` so với Day 24 v1).
- **Chặng T2 (Kế hoạch & Ngân sách):** [audit_plan.md](../../ket-qua/audit_plan.md) — 5 giả thuyết có ngưỡng bác bỏ định lượng, phân bổ 40 lượt soi và nhật ký điều chuyển 4 lượt dự phòng.
- **Chặng T3 (Script đo cả lô):** [batch_checks.py](../../src/batch_checks.py), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv), [script_note.md](../../ket-qua/script_note.md).
- **Chặng T4 (Nhật ký soi, sửa hàng loạt & xác minh):** [audit_log.csv](../../ket-qua/audit_log.csv) (`38` lượt `opened=Y`: `P1=12, P2=13, P3=13`), [fix_log.csv](../../ket-qua/fix_log.csv), [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json) (`0` lô còn cờ), cùng 4 tệp [lo1_fixed.json](../../ket-qua/lo1_fixed.json), [lo3_fixed.json](../../ket-qua/lo3_fixed.json), [lo4_fixed.json](../../ket-qua/lo4_fixed.json), [lo6_fixed.json](../../ket-qua/lo6_fixed.json).
- **Chặng T5 (Báo cáo lỗi model & Phiếu lỗi):** [model_defect_report.md](../../ket-qua/model_defect_report.md) và 5 phiếu lỗi [TK-1.md](../../ket-qua/tickets/TK-1.md), [TK-2.md](../../ket-qua/tickets/TK-2.md), [TK-3.md](../../ket-qua/tickets/TK-3.md), [TK-4.md](../../ket-qua/tickets/TK-4.md), [TK-5.md](../../ket-qua/tickets/TK-5.md).
- **Chặng T6 (QC độc lập & Quyết định):** [qc.csv](../../ket-qua/qc.csv) (`60` hộp hợp lệ, mỗi lô `8–14` hộp), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json).
- **Chặng T7–T8 (Slide bảo vệ & Báo cáo cá nhân):** [present.pdf](../../ket-qua/present.pdf), [202603160_NguyenKhoaMinh.md](202603160_NguyenKhoaMinh.md), [202603156_VuThiNhung.md](202603156_VuThiNhung.md), [202603193_CaoThiThuyHien.md](202603193_CaoThiThuyHien.md).

## 3. Kết luận sau phản biện và điều nhóm bỏ sót

- **Giữ nguyên phán quyết ban đầu (`Release` cả 6 lô trên tệp cuối):** Sau khi đối chiếu chéo toàn bộ số liệu `batch_report_sau_sua.json` (`0` cờ lô) và `qc.csv` (`60` hộp, `0` lỗi nặng, chỉ `3/60 = 5,0%` lỗi chính rải rác ở `lo1` và `lo4`, đều dưới xa ngưỡng lặp `30%`), nhóm giữ nguyên phán quyết `diagnosis.json` và không cần tạo `verdict_revised.json`.
- **Điều nhóm bỏ sót / giới hạn chưa kiểm hết:**
  1. Do giới hạn ngân sách `38/40` lượt mở hộp chỉ tập trung quanh các hộp có sẵn để xác nhận 4 lỗi cả lô, nhóm **chưa quét toàn diện tỷ lệ bỏ sót vật thật (`E5` - False Negative)** ở các vùng khuất/rìa khung hình của cả 36 frame.
  2. Chưa kiểm định `32` hộp nằm ngoài bán kính ngang `50 m` (riêng `lo2` có `31` hộp ngoài `50 m`) và cỡ mẫu lớp `Bus` trong tầm `50 m` còn rất nhỏ (`n=2` ở `lo2`).
  3. Một số lỗi lẻ tự nhiên của PointPillars như hộp ma `E6` ở `15–50 m` (`2,2%–5,5%` sau sửa) và chiều dài `Pedestrian` hơi nhỉnh hơn `0,90 m` chưa được xóa/co thủ công từng hộp vì không phải lỗi cả lô, mà được bàn giao qua phiếu `TK-5` để đội model lọc bằng ngưỡng `pp_score` và tinh chỉnh anchor.

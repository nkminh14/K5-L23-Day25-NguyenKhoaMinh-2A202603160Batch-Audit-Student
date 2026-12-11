# Quyết định cho 6 batch · Nhóm T052

Seed QC: `random.seed("T052")` · lệnh: `python scripts/qc_sample.py draw data --group T052 --fixed ket-qua --out ket-qua/qc.csv` · số box: `60`

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---:|---:|---|---|
| lo1 | **Release** | `L-XY` (đã gỡ trên `lo1_fixed.json`) | 2/9 | 0/9 | cảm biến | Trước sửa lệch `(+0,35; -0,35) m` (`capture_gain` Car `+46,5%`, Cyclist `+64,3%`); sau dịch `(-0,35; +0,35) m` về `L-NONE`, `rate_e7` giảm `25,1% -> 3,2%`, QC `9` hộp tỉ lệ lỗi chính `22,2% <= 30%` |
| lo2 | **Release** | `L-NONE` (giữ gốc) | 0/8 | 0/8 | quy trình | Lô 5 class không có `pp_score` (`114` hộp `<= 50 m`); đáy khớp đất (`+0,079 m` ở Car), `100%` Truck & Pedestrian đạt Bảng 4.3, mở `6` hộp T4 và `8` hộp QC đều `0` lỗi chính/nặng |
| lo3 | **Release** | `L-YAW` trên `Cyclist` (đã gỡ trên `lo3_fixed.json`) | 0/10 | 0/10 | quy trình | Trước sửa `38` hộp `Cyclist` ngược `180°` (`opp_8m = 41,2%`, `corridor_15m = 61,9%`); sau xoay `+3,1416 rad` giảm còn `23,5%` & `38,1%` (`L-NONE`), QC `10` hộp đạt `0` lỗi chính/nặng |
| lo4 | **Release** | `L-SIZE` trên `Car` (đã gỡ trên `lo4_fixed.json`) | 1/8 | 0/8 | model | Trước sửa `135` hộp `Car` bị co `0,85x` giữ đáy (`0,0%` đạt Bảng 4.3, `e3_rate = 35,6%`); sau nhân `1,1765` `--keep-base` nâng lên `64,4%` đạt Bảng 4.3 (`e3_rate = 0,7%`), QC `8` hộp chỉ `1/8` lỗi chính lẻ (`12,5% <= 30%`) |
| lo5 | **Release** | `L-NONE` (giữ gốc) | 0/11 | 0/11 | model | Lô PointPillars chuẩn (`182` hộp `<= 50 m`): `69,1%` Car và `93,9%` Cyclist đạt Bảng 4.3, `capture_gain = 0,0%`; chỉ có hộp ma `E6` lẻ của model (đã lập phiếu `TK-5`), QC `11` hộp `0` lỗi chính/nặng |
| lo6 | **Release** | `L-Z` toàn lô (đã gỡ trên `lo6_fixed.json`) | 0/14 | 0/14 | cảm biến | Trước sửa toàn bộ `192` hộp bay cao `+0,40 m` (`base - ground` Car `+0,518 m`, `rate_e2 = 70,3%`); sau hạ `dz = -0,4 m` về `+0,118 m` (`L-NONE`), QC `14` hộp `0` lỗi chính/nặng |

Luật quyết định nhóm dùng: **Giữ nguyên luật quyết định trong README và `qc_sample.py`** — xét phán quyết trên **tệp cuối sau sửa** (`final_file`): mọi lô đều có `>= 8` hộp đủ điều kiện QC trong bán kính `50 m` (tổng `60` hộp), `batch_report_sau_sua.json` không còn bất kỳ lô nào bị gắn cờ `L-*`, và trên mẫu QC không có mã lỗi chính/nặng nào lặp vượt ngưỡng `30%` cỡ mẫu của lô; các lỗi lẻ cố hữu của model PointPillars (`E6` ở xa, sai lệch nhẹ chiều dài `Car`/`Pedestrian`) xuất hiện đồng đều giữa các lô nên được đưa vào báo cáo lỗi model cùng 5 phiếu `TK-1`…`TK-5` và nghiệm thu **Release** cả 6 lô.

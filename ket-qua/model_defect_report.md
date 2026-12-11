# Báo cáo lỗi model · Nhóm T052

## 1. Tóm tắt

Qua kiểm định 6 lô (`1.092` hộp gốc, `1.060` hộp trong bán kính `50 m`), nhóm phát hiện **4 lô mắc lỗi cả lô** với 4 cơ chế khác nhau: **`lo1` mắc `L-XY`** (toàn bộ `220` hộp bị dịch tịnh tiến `(+0,35; -0,35) m` khỏi cụm điểm LiDAR), **`lo3` mắc `L-YAW`** (`38` hộp `Cyclist` bị đảo ngược hướng `180°`), **`lo4` mắc `L-SIZE`** (`135` hộp `Car` bị co kích thước hệ số `0,85` giữ nguyên đáy khiến `0%` hộp đạt Bảng 4.3), và **`lo6` mắc `L-Z`** (`192` hộp toàn lô bay cao hơn mặt đường `+0,40 m`). Hai lô **`lo2`** (bộ nhãn 5 class gồm cả `Truck`, `Bus`, để trống `pp_score`) và **`lo5`** (PointPillars chuẩn) không có lỗi cả lô (`L-NONE`). Nhóm đã áp dụng 4 phép biến đổi ngược bằng `scripts/fix_lot.py` cho `lo1, lo3, lo4, lo6`, giúp xóa sạch 100% cờ lỗi cả lô trong `batch_report_sau_sua.json` và giảm tổng số cờ mức hộp từ `639` xuống `435` (`-31,9%`). Ngoài lỗi cài đặt theo lô, bản thân model PointPillars có lỗi tự nhiên lặp lại trên mọi lô là sinh hộp ma `E6` ở `15–50 m` khi điểm tin cậy thấp, dự đoán chiều dài `Car` hơi ngắn (`~4,04 m`) và `Pedestrian` hơi rộng chiều dài (`0,88–0,98 m`).

## 2. Lỗi theo class × khoảng cách × batch

Bảng dưới thống kê `số hộp bị gắn cờ script / tổng số hộp trong tầm (riêng số cờ E6 < 5 điểm)` trên dữ liệu gốc trước sửa (nguồn: `ket-qua/flags.csv` và `ket-qua/batch_report.json`):

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 18/29 (E6:2) | 31/55 (E6:6) | 24/57 (E6:4) | `flags.csv`, `batch_report.json` (`L-XY`) |
| lo1 | Cyclist | 9/9 (E6:0) | 32/35 (E6:2) | 8/25 (E6:2) | `flags.csv` (`rate_cyclist_e7 = 0,435`) |
| lo1 | Pedestrian | 1/1 (E6:0) | 3/3 (E6:1) | 4/5 (E6:1) | `flags.csv` (`rate_pedestrian_e7 = 0,333`) |
| lo2 | Car | 1/17 (E6:0) | 5/17 (E6:0) | 4/27 (E6:0) | `flags.csv`, `batch_report.json` (`L-NONE`) |
| lo2 | Truck | 0/3 (E6:0) | 1/3 (E6:0) | 0/2 (E6:0) | `flags.csv` (`in_table_4_3 = 1,00`) |
| lo2 | Bus | 0/0 (E6:0) | 0/0 (E6:0) | 1/2 (E6:0) | `flags.csv` (`n=2 <= 50 m`) |
| lo2 | Cyclist | 1/3 (E6:0) | 5/16 (E6:0) | 4/11 (E6:0) | `flags.csv`, `audit_log.csv` |
| lo2 | Pedestrian | 2/3 (E6:0) | 1/5 (E6:0) | 1/5 (E6:1) | `flags.csv` (`in_table_4_3 = 1,00`) |
| lo3 | Car | 5/31 (E6:0) | 7/43 (E6:2) | 23/64 (E6:2) | `flags.csv` (đối chứng `Car` không ngược yaw) |
| lo3 | Cyclist | 4/9 (E6:0) | 6/15 (E6:0) | 6/14 (E6:0) | `batch_report.json` (`opp_8m = 41,2%`, `L-YAW`) |
| lo3 | Pedestrian | 0/0 (E6:0) | 1/3 (E6:0) | 2/4 (E6:0) | `flags.csv` |
| lo4 | Car | 22/28 (E6:0) | 43/51 (E6:4) | 24/56 (E6:5) | `batch_report.json` (`in_table_4_3 = 0,0`, `L-SIZE`) |
| lo4 | Cyclist | 3/4 (E6:0) | 10/16 (E6:0) | 1/10 (E6:0) | `flags.csv` (đối chứng `Cyclist` `96,7%` đạt chuẩn) |
| lo4 | Pedestrian | 0/0 (E6:0) | 1/2 (E6:0) | 2/3 (E6:0) | `flags.csv` |
| lo5 | Car | 9/29 (E6:0) | 17/36 (E6:8) | 16/58 (E6:2) | `flags.csv`, `audit_log.csv` (`L-NONE`, có `E6` lẻ) |
| lo5 | Cyclist | 3/4 (E6:0) | 12/24 (E6:0) | 6/21 (E6:0) | `flags.csv`, `batch_report.json` |
| lo5 | Pedestrian | 1/2 (E6:0) | 3/6 (E6:0) | 2/2 (E6:0) | `batch_report.json` (`med_l = 0,982 m`) |
| lo6 | Car | 29/32 (E6:1) | 33/51 (E6:3) | 32/45 (E6:4) | `batch_report.json` (`rate_car_e2 = 0,711`, `L-Z`) |
| lo6 | Cyclist | 9/9 (E6:0) | 25/31 (E6:0) | 6/19 (E6:0) | `batch_report.json` (`rate_cyclist_e2 = 0,678`, `L-Z`) |
| lo6 | Pedestrian | 0/0 (E6:0) | 2/3 (E6:0) | 2/2 (E6:0) | `batch_report.json` (`rate_pedestrian_e2 = 0,800`) |

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | cảm biến | Mọi class (`Car`, `Cyclist`, `Pedestrian`) đều lệch cùng một vector phẳng `(+0,35; -0,35) m` độc lập với loại vật thể hay kích thước, đặc trưng của lệch ma trận ngoại tham (extrinsic translation) hoặc trễ đồng bộ vị trí ego khi xuất lô. |
| lo2 | quy trình | Lô sạch (`L-NONE`), sinh từ nhánh gán nhãn/pipeline 5 class (`Car, Truck, Bus, Cyclist, Pedestrian`) không xuất trường `pp_score`/`pp_id`; kích thước `Car` trung vị `4,39×1,83×1,56 m` sát chuẩn VF (`4,42×1,80×1,55 m`). |
| lo3 | quy trình | Chỉ riêng lớp `Cyclist` (`38/38` hộp) bị cộng lệch `180°` (`+pi` rad), trong khi `Car` (`n=138`) và `Pedestrian` (`n=7`) cùng frame giữ nguyên hướng đúng — lỗi ánh xạ quy ước chiều mũi hộp cho riêng lớp `Cyclist` ở khâu hậu xử lý/chuyển đổi định dạng xuất. |
| lo4 | model | Chỉ riêng lớp `Car` (`135` hộp) bị nhân co kích thước đồng nhất hệ số `0,85` giữ nguyên đáy (`med = 3,54×1,49×1,27 m`), còn `Cyclist` (`1,90×0,68×1,77 m`) bình thường — lỗi sai tham số anchor/head hồi quy kích thước của riêng nhánh `Car` khi suy luận lô này. |
| lo5 | model | Lô không có lỗi cả lô (`L-NONE`), chỉ mang các sai số tự nhiên cố hữu của model PointPillars trên mọi lô: sinh hộp ma `E6` ở vùng điểm thưa (`s02f33:p9` có `0` điểm LiDAR), hộp `Pedestrian` hơi phình chiều dài (`med_l = 0,982 m > 0,90 m`). |
| lo6 | cảm biến | Cả 3 class cùng bay cao hơn mặt đường thực tế một hằng số `dz ≈ +0,40 m` (`base - ground_z` tăng lên `+0,518 m` ở `Car` và `+0,555 m` ở `Cyclist` so với nền `+0,08..+0,14 m` của lô sạch) — điển hình của sai lệch chiều cao gắn LiDAR so với mặt đất (`sensor mounting height offset`). |

## 4. So với Day 24

- **Khác biệt bản chất giữa lỗi người gán (Day 24) và lỗi model (Day 25):** Ở Day 24, lỗi của con người mang tính **ngẫu nhiên, cục bộ theo người gán và mệt mỏi** (quên gán cờ `occluded`, kéo thiếu đuôi xe bị khuất bóng râm, đặt đáy hộp lệch vài chục cm ở từng hộp rời rạc nên không thể sửa bằng một phép biến đổi chung). Ngược lại, lỗi của pre-label ở Day 25 phân tách rõ thành **hai tầng**: (1) lỗi hệ thống cả lô (`L-XY`, `L-YAW`, `L-SIZE`, `L-Z`) lặp lại hằng số toán học chính xác trên hàng trăm hộp — sửa được tức thì bằng `fix_lot.py`; và (2) thiên lệch cấu trúc của kiến trúc mạng PointPillars lặp lại xuyên suốt 5 lô (`lo1, lo3, lo4, lo5, lo6`).
- **Hai điểm yếu trùng khớp với lỗi nhóm gặp ở Day 24:**
  1. **Nhầm đầu–đuôi `180°` (`E1`) trên `Cyclist` ở tầm trung–xa (`15–40 m`):** Ở Day 24 các thành viên dễ đặt ngược hướng `Cyclist` nếu chỉ nhìn đám mây điểm 3D mà quên đối chiếu ảnh camera 2D; PointPillars cũng mắc chính điểm yếu này trên các hộp lẻ ở `lo1, lo5, lo6` (và nặng thành cả lô ở `lo3`) vì trụ điểm người–xe hai bánh gần như đối xứng trước–sau.
  2. **Ước lượng thiếu chiều dài xe bị che một đầu (`E3`/`E7`) và bỏ sót/nhận nhầm ở vùng thưa điểm (`> 30 m`):** Ở Day 24 người mới gán thường ôm hộp vừa khít cụm điểm nhìn thấy thay vì suy diễn đủ chiều dài xe `~4,4 m`; tương tự, PointPillars trên `lo1, lo3, lo5, lo6` cho trung vị chiều dài `Car` chỉ `3,99–4,12 m` (ngắn hơn chuẩn VF `4,42 m` và ngắn hơn lô `lo2` `4,39 m`), đồng thời phát sinh hộp ma `E6` ở vùng cự ly `> 25 m` khi chưa lọc ngưỡng `pp_score`.

## 5. Chưa xem

- **Các hộp ngoài bán kính ngang `50 m` (`32` hộp, chủ yếu `31` hộp ở `lo2` và `1` hộp ở `lo1`):** Nhóm chưa mở soi vì nằm ngoài vùng đánh giá QC/chi phí sửa (`MAX_RANGE = 50 m`) và mật độ tia LiDAR quá thưa để xác quyết bằng mắt mà không tốn ngân sách 40 lượt.
- **Tỷ lệ bỏ sót vật thật toàn phần (`E5` - Recall thực tế trên tất cả 36 frame):** Do ngân sách giới hạn `38/40` lượt mở hộp tập trung vào xác nhận và hậu kiểm 4 lô hỏng, nhóm chỉ kiểm tra `E5` xung quanh lân cận các hộp đã mở chứ chưa quét hết 100% góc khuất của cả 36 frame để đếm tổng số vật thể bị model bỏ sót.
- **Lớp `Bus` ở `lo2` chỉ có `2` hộp trong tầm `50 m` (`4` hộp toàn lô):** Nhóm mới mở `1` hộp `Bus` ở Vòng 2 (`audit_log.csv`) để kiểm chứng âm tính, chưa đủ cỡ mẫu thống kê để kết luận hành vi tổng quát trên lớp `Bus`.

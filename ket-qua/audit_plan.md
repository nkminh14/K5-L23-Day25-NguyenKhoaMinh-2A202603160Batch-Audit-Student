# Kế hoạch kiểm định · Nhóm T052

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (Lỗi độ cao cả lô `L-Z` trên `Car` hoặc toàn lô):** Ít nhất một lô trong `lo1`–`lo6` bị lệch trục cao độ `z` hệ thống (mọi box cùng bay lơ lửng hoặc chìm dưới mặt đường) do sai gốc cao độ cảm biến hoặc hậu xử lý của model. **Bác bỏ nếu:** trên mọi class có `n >= 5` của cả 6 lô, độ lệch trung vị giữa đáy box và mặt đất cục bộ thỏa `|median(base - ground_z)| <= 0.20 m`, độ lệch so với mốc chuẩn VF `|median(base) - REF_BASE| <= 0.25 m`, và tỉ lệ box bị cờ `E2` trong class đó `<= 25%`.
- **H2 (Lỗi kích thước cả lô `L-SIZE` do sai hệ số co giãn hoặc nhầm anchor):** Có ít nhất một lô mà một class chính (`Car` n = 82–142 hoặc `Cyclist` n = 30–69) bị phóng to hoặc thu nhỏ đồng loạt theo `l`, `w` hoặc `h`. **Bác bỏ nếu:** với mọi class có `n >= 5` trên từng lô, trung vị `l, w, h` không lệch quá `12%` so với trung vị liên lô (cross-lot median của 6 lô) và tỉ lệ box nằm trọn trong Bảng 4.3 đạt `>= 70%` (tỉ lệ cờ `E3 <= 25%`).
- **H3 (Lỗi lệch tâm mặt bằng cả lô `L-XY` do sai ngoại tham cảm biến / trễ khung hình):** Có ít nhất một lô mà tâm box `(x, y)` bị dịch tịnh tiến một vector cố định `(dx, dy)` so với đám mây điểm LiDAR thực của đối tượng. **Bác bỏ nếu:** độ lớn vector lệch trung vị `hypot(median(dx_pts), median(dy_pts))` (đo trên các box cự ly `<= 35 m` có đủ điểm LiDAR lân cận) ở mọi class `n >= 5` của cả 6 lô đều `<= 0.22 m`.
- **H4 (Lỗi ngược hướng cả lô `L-YAW`, đặc biệt ở các lô nhiều `Cyclist` như `lo1` n=69, `lo6` n=59, `lo5` n=49):** Có ít nhất một lô bị đảo ngược góc `yaw` (~180° hoặc lệch trục 90°) đồng loạt trên `Cyclist` hoặc `Car`. **Bác bỏ nếu:** tỉ lệ `Cyclist` lệch hướng `> 135°` so với `Car` gần nhất trong bán kính `8 m` không vượt `40%` ở bất kỳ lô nào (hoặc khi mở ≥ 3 box kết hợp đối chiếu ảnh camera 2D trong CVAT xác nhận các xe đó đi ngược chiều thật sự).
- **H5 (Cảnh báo giả do cỡ mẫu nhỏ ở `lo2` với `Bus` n=4, `Truck` n=11):** `lo2` là lô duy nhất có `Bus` (4 box) và `Truck` (11 box); biến thiên kích thước tự nhiên của xe tải/xe buýt dễ kích hoạt nhầm cảnh báo `L-SIZE`. **Bác bỏ lỗi cả lô trên `Bus`/`Truck` của `lo2` nếu:** cỡ mẫu `n < 5` (với `Bus`) hoặc khi mở xem 3 box trên CVAT thấy khung bao đã ôm sát điểm LiDAR của từng loại thùng xe thực tế.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box `z - h/2` và `median(base - ground_z)` | Mọi class có `n >= 5` | Mặt đất cục bộ `ctx.ground_z` (vành 0–4 m) và `REF_BASE` trong README | `\|median(base - ground_z)\| > 0.22 m` (hoặc `\|median(base) - REF_BASE\| > 0.25 m` nếu thiếu mặt đất) → `L-Z` |
| Trung vị `l, w, h`, tỉ lệ đạt Bảng 4.3 và tỉ lệ lệch so với trung vị 6 lô | Mọi class có `n >= 5` | Bảng 4.3 và trung vị liên lô của 6 lô | Trung vị một cạnh lệch `> 12%` so với liên lô kèm tỉ lệ đạt Bảng 4.3 `< 50%` (hoặc tỉ lệ `E3 > 40%`) → `L-SIZE` |
| Vector lệch tâm mặt bằng `(median_dx, median_dy)` giữa cụm điểm LiDAR và tâm box | Mọi class có `n >= 5` (xét box có `>= 15` điểm LiDAR) | Tâm cụm điểm thực tế trong vùng mở rộng quanh box và đối chiếu 6 lô | `hypot(median_dx, median_dy) > 0.22 m` và cùng chiều trên `>= 70%` box đủ điểm → `L-XY` |
| Tỉ lệ `Cyclist` ngược hướng (`yaw_diff > 135°`) với `Car` gần nhất trong `8 m` (`ctx.neighbors`) | `Cyclist` (khi có `>= 5` cặp gần `Car`) | Hướng luồng xe `Car` cùng làn và tỉ lệ nền của 5 lô còn lại | Tỉ lệ ngược hướng `> 45%` và cao hơn trung vị các lô khác `> 25` điểm phần trăm → nghi `L-YAW` (bắt buộc mở camera xác nhận) |
| Độ thẳng hàng hướng chính trục hộp chữ nhật đám mây điểm (PCA / bounding orientation) & hướng vận động theo chuỗi frame | `Car`, `Cyclist` (`n >= 5`) | Góc `yaw` của pre-label | Trung vị độ lệch góc trục `> 25°` hoặc cụm lệch quanh `90°`/`180°` trên `> 50%` box → nghi `L-YAW` |
| Tỉ lệ cờ lỗi mức box (`E2`, `E3`, `E6`, `E7`) | Từng class trong từng lô | Tỉ lệ nền trung bình trên 6 lô | Một mã `E*` vượt `40%` tổng số box của class (`n >= 5`) và gấp `>= 2` lần trung vị liên lô |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 4 | 2 | 1 | 7 |
| lo2 | 0 | 4 | 2 | 1 | 7 |
| lo3 | 0 | 3 | 2 | 1 | 6 |
| lo4 | 0 | 3 | 2 | 1 | 6 |
| lo5 | 0 | 4 | 2 | 1 | 7 |
| lo6 | 0 | 4 | 2 | 1 | 7 |
| **Cộng** | **0** | **22** | **12** | **6** | **40** |

Cách rút box:
- **Lô có cờ cảnh báo từ script:** Vòng 2 mở `3–4` box thuộc đúng class bị cờ (2 box có độ lệch chỉ số lớn nhất ở cự ly `< 30 m` + 1–2 box rút ngẫu nhiên khác frame với `random.seed("T052")`). Sau khi chạy `fix_lot.py`, Vòng 3 mở ít nhất `2` box khác (chưa mở ở Vòng 2) để xác minh độc lập.
- **Lô không có cờ từ script:** Vòng 2 mở `3` box ngẫu nhiên phân tầng theo class (`Car`, `Cyclist`) ở cự ly `< 35 m` để kiểm tra âm tính giả (nhất là lỗi hướng đầu–đuôi `E1`/`L-YAW` mà đám mây điểm đối xứng khó phân biệt); nếu không sửa lô thì ngân sách Vòng 3 và Dự phòng của lô đó được giữ lại hoặc điều chuyển sang lô có cảnh báo phức tạp.

## 4. Khi nào dừng, khi nào kết luận

- **Script cảnh báo một batch:** Mở tối đa `3–4` box ở các frame khác nhau, bật cả góc nhìn cạnh (side/front view) đối chiếu mặt đất LiDAR lẫn ảnh camera 2D (xem đầu xe/người đi xe đạp) để xác nhận đúng bản chất lỗi và ước lượng tham số sửa trước khi áp dụng cho cả batch.
- **Coi batch không có lỗi hàng loạt (`L-NONE`) khi:** Không có class nào (`n >= 5`) vượt ngưỡng cảnh báo liên lô của script, **và** mở ngẫu nhiên `3` box ở các frame khác nhau không thấy cùng một mã lỗi `E1–E4, E7` lặp lại từ `2` box trở lên (nếu chỉ gặp `E5`/`E6` rải rác ở xa thì ghi nhận là lỗi lẻ của model vào ticket).
- **Kết luận là lỗi hàng loạt (`L-*`) khi:** (1) Chỉ số thống kê trên một class có `n >= 5` lệch vượt ngưỡng rõ rệt so với cả mốc vật lý (mặt đất / điểm LiDAR / Bảng 4.3) lẫn 5 lô còn lại của cùng model, **và** (2) ít nhất `3/3` hoặc `3/4` box mở kiểm chứng ở các frame khác nhau đều biểu hiện cùng một kiểu lệch có hướng/hệ số nhất quán.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 16:05: dùng 1 lượt dự phòng ở Vòng 2 cho `lo3` (`3 -> 4` lượt mở) và `lo4` (`3 -> 4` lượt mở) vì cần mở thêm 1 hộp lớp đối chứng (`Car` ở `lo3`, `Cyclist` ở `lo4`) để xác nhận lỗi chỉ khu trú trên một class trước khi chạy `fix_lot.py --class`.
- thay đổi 16:32: dùng 1 lượt dự phòng ở Vòng 3 cho `lo1` (`2 -> 3` lượt mở) và `lo6` (`2 -> 3` lượt mở) vì hai lô này áp dụng phép dịch toàn lô trên mọi class (`dx, dy` ở `lo1`; `dz` ở `lo6`) nên cần xác minh đủ đa lớp sau sửa; giữ lại 2 lượt dự phòng của `lo2` và `lo5` không dùng tới (tổng thực mở `38/40` lượt).

# TK-4 · Hộp 3D toàn lô lo6 bay lơ lửng +0,40 m trên mặt đường

- **Mã:** TK-4
- **Batch:** lo6
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** L-Z
- **Hiện tượng:** Toàn bộ `192` hộp thuộc cả 3 lớp (`128 Car, 59 Cyclist, 5 Pedestrian`) trong `lo6` có đáy hộp `z - h/2` bay cao hơn mặt đất LiDAR cục bộ trung bình `+0,40 m` so với mức chuẩn của các lô sạch (`rate_e2 = 70,3%` toàn lô).
- **Bằng chứng:** `ket-qua/batch_report.json` gắn cờ `lo6` mã `L-Z` với `median_base_minus_ground_car = +0,518 m` (lô sạch `+0,049..+0,143 m`), `median_base_minus_ground_cyclist = +0,555 m` (lô sạch `+0,026..+0,116 m`), và khoảng hở đáy so với phân vị thứ 5 cột điểm `col_p5` là `+0,386 m` trên `Car`; `ket-qua/audit_log.csv` dòng 39–42 (`P1` soi góc chiếu cạnh Side-view 4 hộp ở Vòng 2) xác nhận khoảng trống không khí ~0,4 m dưới gầm bánh xe ở mọi hộp.
- **Ví dụ:** Frame `s01f56`, hộp `p16` (`Car`, `pp_id=572`, đáy gốc cao hơn mặt đường `+0,48 m`, sau hạ `dz = -0,40 m` còn `+0,08 m`); frame `s02f34`, hộp `p4` (`Cyclist`, `pp_id=240`, khoảng hở đáy giảm từ `+0,48 m` về `+0,08 m`).
- **Tác động:** Ảnh hưởng `192/192` hộp của `lo6`; dù BEV IoU nhìn từ trên không đổi nhưng 3D IoU giảm mạnh và tâm 3D lệch `0,40 m > 0,30 m`, khiến gần như mọi hộp đều tính là phải sửa nếu Release trực tiếp.
- **Đề nghị:** Kiểm tra thông số độ cao gắn cảm biến LiDAR (`sensor_height` / `z_offset`) trong cấu hình tiền xử lý point cloud khi chạy lô `lo6`.
- **Đã làm:** Nhóm đã hạ toàn lô bằng `fix_lot.py --dz -0.4` ra `ket-qua/lo6_fixed.json` (`median_base_minus_ground_car` về `+0,118 m`, `Cyclist` về `+0,155 m`, gỡ sạch cờ `L-Z`) và kiểm chứng chéo 3 hộp mới ở Vòng 3 (`audit_log.csv` dòng 43–45).

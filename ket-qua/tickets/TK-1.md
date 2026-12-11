# TK-1 · Lệch tịnh tiến mặt bằng (+0,35; −0,35) m toàn lô lo1

- **Mã:** TK-1
- **Batch:** lo1
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** L-XY
- **Hiện tượng:** Toàn bộ `220` hộp của cả 3 lớp (`Car`, `Cyclist`, `Pedestrian`) trong `lo1` bị dịch lệch mặt phẳng ngang một vector cố định `dx ≈ +0,35 m, dy ≈ -0,35 m` (khoảng cách lệch phẳng `0,495 m` > ngưỡng `0,30 m` của `E7`) so với đám mây điểm LiDAR thực tế.
- **Bằng chứng:** `ket-qua/batch_report.json` ghi nhận `capture_gain_pct_car = +46,5%` tại phép dịch `[-0,40; +0,35] m`, `capture_gain_pct_cyclist = +64,3%` tại `[-0,35; +0,35] m`, `rate_cyclist_e7 = 0,435`; `ket-qua/audit_log.csv` dòng 3–6 (Vòng 2, `P2` mở 4 hộp) thấy cả 4 hộp đều hụt khỏi sườn điểm LiDAR về cùng góc `+x, -y`, và dòng 7–9 (Vòng 3, `P3` mở 3 hộp khác sau dịch) xác nhận hộp đã ôm khít cụm điểm.
- **Ví dụ:** Frame `s04f15`, hộp `p1` (`Car`, `pp_id=64`: trước sửa chỉ chứa `894` điểm LiDAR, sau dịch `(-0,35; +0,35) m` chứa `2.770` điểm); frame `s03f49`, hộp `p7` (`Cyclist`, `pp_id=823`: tăng từ `158` lên `449` điểm).
- **Tác động:** Ảnh hưởng `220/220` hộp (`142 Car, 69 Cyclist, 9 Pedestrian`); đặc biệt với lớp hẹp như `Cyclist` (rộng `0,70 m`) và `Pedestrian` (`0,82 m`), độ lệch `0,495 m` làm BEV IoU tụt xuống dưới `0,50`, biến toàn bộ hộp thành cặp thừa + thiếu nếu Release bản gốc.
- **Đề nghị:** Đội model/pipeline rà soát bước áp ma trận ngoại tham LiDAR–ego hoặc bước bù chuyển động ego (motion compensation) khi xuất pre-label cho `lo1`.
- **Đã làm:** Nhóm đã dịch ngược toàn lô bằng `fix_lot.py --dx -0.35 --dy 0.35` ra `ket-qua/lo1_fixed.json` (`rate_e7` toàn lô giảm từ `25,1%` xuống `3,2%`, cờ `L-XY` được gỡ hoàn toàn); các lỗi lẻ còn sót (như hộp ma ở xa) giữ nguyên để đội model xử lý bằng ngưỡng điểm tin cậy.

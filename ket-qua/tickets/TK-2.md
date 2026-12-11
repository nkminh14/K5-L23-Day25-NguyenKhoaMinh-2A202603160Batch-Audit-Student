# TK-2 · Đảo ngược hướng yaw 180° trên toàn bộ lớp Cyclist ở lo3

- **Mã:** TK-2
- **Batch:** lo3
- **Mức:** nang (nặng)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** L-YAW
- **Hiện tượng:** Toàn bộ `38` hộp lớp `Cyclist` trong `lo3` bị quay ngược đầu–đuôi `180°` (`+pi` rad) so với chiều người lái và chiều di chuyển thực tế, trong khi `138` hộp `Car` và `7` hộp `Pedestrian` cùng lô giữ đúng hướng.
- **Bằng chứng:** `ket-qua/batch_report.json` cảnh báo `lo3` mã `L-YAW` với `cyclist_opp_car_8m_rate = 0,412` (`7/17` hộp ngược hướng `Car` gần nhất trong `8 m`) và `cyclist_opp_corridor_15m_rate = 0,619` (`13/21` hộp ngược luồng `Car` song song trong `15 m`, cao nhất trong 6 lô); `ket-qua/audit_log.csv` dòng 18–21 (`P3` mở 3 hộp `Cyclist` + 1 hộp `Car` đối chứng ở Vòng 2) đối chiếu camera 2D thấy cả 3/3 xe máy/xe đạp đều hướng mũi hộp về phía đuôi xe, còn hộp `Car` đúng chiều mũi xe.
- **Ví dụ:** Frame `s01f33`, hộp `p3` (`Cyclist`, `pp_id=439`, `yaw` gốc `164,4°` ngược chiều bánh trước trên camera, sau sửa thành `344,4°`); frame `s03f45`, hộp `p3` (`Cyclist`, `pp_id=957`, `yaw` gốc `182,8°` → `2,8°`) và frame `s05f24`, hộp `p9` (`Cyclist`, `pp_id=483`, `yaw` gốc `184,4°` → `4,4°`).
- **Tác động:** Làm hỏng `100%` nhãn hướng của lớp `Cyclist` (`38` hộp) trong `lo3`; nếu Release không sửa sẽ dạy sai hoàn toàn vector vận tốc/dự báo quỹ đạo người đi xe hai bánh cho mô hình tự hành.
- **Đề nghị:** Kiểm tra bước quy đổi góc `yaw` riêng cho class ID của `Cyclist` trong script xuất kết quả hậu xử lý của `lo3` (nghi ngờ cộng nhầm hằng số `pi` khi đổi hệ trục class `Cyclist`).
- **Đã làm:** Nhóm đã xoay lại riêng lớp `Cyclist` bằng `fix_lot.py --class Cyclist --dyaw 3.1416` ra `ket-qua/lo3_fixed.json` (`opp_car_8m_rate` giảm từ `41,2%` xuống `23,5%`, `opp_corridor_15m_rate` giảm từ `61,9%` xuống `38,1%`), xác minh Vòng 3 trên 2 hộp khác (`audit_log.csv` dòng 22–23) đều trùng chiều camera; vẫn còn một vài hộp lẻ ở xa có nhiễu góc tự nhiên của model.

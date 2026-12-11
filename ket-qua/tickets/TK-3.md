# TK-3 · Co kích thước lớp Car theo hệ số 0,85 giữ đáy ở lo4

- **Mã:** TK-3
- **Batch:** lo4
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** L-SIZE
- **Hiện tượng:** Toàn bộ `135` hộp lớp `Car` trong `lo4` bị thu nhỏ đồng loạt cả dài, rộng, cao theo hệ số `0,85x` (trung vị `3,540 × 1,486 × 1,274 m`, `0,0%` hộp nằm trong Bảng 4.3) nhưng đáy hộp `z - h/2` vẫn giữ ở `-1,699 m`, trong khi lớp `Cyclist` (`n=30`, `96,7%` đạt Bảng 4.3) không bị ảnh hưởng.
- **Bằng chứng:** `ket-qua/batch_report.json` gắn cờ `lo4` mã `L-SIZE` với `in_table_4_3_car = 0,0`, `e3_rate_car = 0,356` (so với `in_table_4_3_car = 57%–69%` và `e3_rate_car = 0,000–0,007` ở `lo1, lo3, lo5`); `ket-qua/audit_log.csv` dòng 25–28 (`P3` mở 3 hộp `Car` + 1 hộp `Cyclist` ở Vòng 2) thấy hộp `Car` cắt hụt cả cản trước/sau lẫn mui xe nhưng bánh xe vẫn chạm đất.
- **Ví dụ:** Frame `s04f07`, hộp `p6` (`Car`, `pp_id=156`, kích thước gốc `4,06 × 1,58 × 1,29 m` chỉ bọc `2.424` điểm, sau nhân `1,1765` giữ đáy thành `4,78 × 1,86 × 1,52 m` bọc đủ `4.423` điểm thân xe); frame `s04f27`, hộp `p7` (`Car`, `pp_id=405`, `3,92 × 1,57 × 1,23 m`, tăng từ `1.086` lên `2.490` điểm).
- **Tác động:** Hỏng kích thước `135/135` hộp `Car` (`79,4%` tổng số hộp của `lo4`), làm mất điểm LiDAR vùng vỏ xe và gây phạt chỉnh sửa cạnh (`> 0,2 m`) trên hầu hết xe ô tô nếu Release bản gốc.
- **Đề nghị:** Kiểm tra cấu hình anchor size hoặc hệ số giải chuẩn hóa kích thước (`box_coder` / `scale`) của head `Car` khi chạy inference cho `lo4`.
- **Đã làm:** Nhóm đã phóng lại riêng lớp `Car` với `fix_lot.py --class Car --scale-l 1.1765 --scale-w 1.1765 --scale-h 1.1765 --keep-base` ra `ket-qua/lo4_fixed.json`, nâng tỉ lệ đạt Bảng 4.3 của `Car` từ `0,0%` lên `64,4%` và kéo `e3_rate_car` từ `35,6%` xuống `0,7%`; xác minh Vòng 3 đạt yêu cầu.

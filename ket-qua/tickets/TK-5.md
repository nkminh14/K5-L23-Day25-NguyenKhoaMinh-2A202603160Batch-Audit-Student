# TK-5 · Hộp ma E6 ít điểm ở tầm xa và thiên lệch kích thước cố hữu của PointPillars

- **Mã:** TK-5
- **Batch:** lo5
- **Mức:** nhe (nhỏ)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** E6
- **Hiện tượng:** Xuyên suốt cả 5 lô dùng PointPillars (`lo1, lo3, lo4, lo5, lo6`), model sinh rải rác `2,2%–8,2%` hộp có `< 5` điểm LiDAR (trong đó nhiều hộp `0` điểm hoàn toàn rỗng là hộp ma `E6` có `pp_score` thấp hoặc `null` ở cự ly `18–50 m`), đồng thời có thiên lệch nhẹ ước lượng `Car` hơi ngắn (`med_l = 3,99–4,12 m` so với `4,39 m` ở `lo2`) và `Pedestrian` hơi dài (`med_l = 0,88–0,98 m` vượt biên `0,90 m` của Bảng 4.3).
- **Bằng chứng:** `ket-qua/batch_report_sau_sua.json` cho thấy sau khi đã gỡ hết lỗi cả lô, tỉ lệ cờ `E6` (`< 5` điểm) vẫn xuất hiện ở mọi lô PointPillars: `lo1` (`2,3%`), `lo3` (`2,2%`), `lo4` (`4,1%`), `lo5` (`5,5%`, riêng `Car` tầm `15–30 m` có `8/36` hộp), `lo6` (`3,1%`), trong khi lô `lo2` chỉ có `0,9%`; `ket-qua/audit_log.csv` dòng 32 (`P1` mở hộp ở `lo5` Vòng 2) xác nhận hộp ma thực tế trên cả LiDAR lẫn camera.
- **Ví dụ:** Lô `lo5`, frame `s02f33`, hộp `p9` (`Car`, `pp_id=810`, tọa độ `(-26,1; 7,3) m`, `0` điểm LiDAR bên trong, ảnh camera chỉ có mặt đường/vật cản ven đường trống); ngoài ra ở `lo5` lớp `Pedestrian` (`n=10`) có trung vị chiều dài `0,982 m` (`8/10` hộp vượt `0,90 m`).
- **Tác động:** Đây là lỗi lẻ/cố hữu của model xuất hiện đồng đều trên các lô nên không làm hỏng cả lô (các lô vẫn đủ chuẩn `Release`), nhưng làm tốn thêm chi phí xóa hộp thừa (`0,3` công/hộp) cho đội gán nhãn.
- **Đề nghị:** Nâng ngưỡng lọc `score_threshold` (ví dụ `>= 0,30` cho `Car` ở `> 25 m`) kết hợp bộ lọc hậu xử lý loại bỏ hộp pre-label có `0` điểm LiDAR trong bán kính `35 m`, và tinh chỉnh lại prior chiều dài anchor `Car`/`Pedestrian` trên tập huấn luyện VF.
- **Đã làm:** Nhóm giữ nguyên `lo5` là `L-NONE` (không xóa tay hàng loạt để tránh xóa nhầm xe thật bị che khuất ở xa `35–50 m`) và ghi nhận đầy đủ vào báo cáo lỗi model cùng phiếu này để đội model cải tiến ở vòng huấn luyện sau.

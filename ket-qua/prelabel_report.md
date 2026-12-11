# Pre-label có tiết kiệm công không · Nhóm T052

Frame Day 24 đã đo: `s01f02` · bản CSV sau khi sửa: `local/t1_final.csv` · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s01f02`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 7 | 3 | 2 | 2 | 4,1 |
| pre-label → Day 24 v1 | 6 | 4 | 2 | 4 | 6,6 |
| bản bạn sửa → Day 24 v1 | 11 | 1 | 0 | 2 | 2,5 |

Vẽ mới toàn bộ tốn 1 × số box (`12` công với bản nhóm sửa, `14` công với bản chuẩn Day 24 v1). Sửa pre-label tiết kiệm được: **65,8%** so với vẽ mới bản nhóm sửa (`(12 - 4,1) / 12 = 0,658`) và **52,9%** so với vẽ mới toàn bộ 14 hộp của Day 24 v1 (`(14 - 6,6) / 14 = 0,529`); sau khi xử lý 10 hộp đầu theo `pp_id` và vẽ bù 2 vật bị sót, khoảng cách công còn lại tới Day 24 v1 chỉ còn **2,5** đơn vị (đạt **82,1%** đường tới nhãn chuẩn).

Một lỗi `checks.py` bắt được: **Hộp ma ít điểm `E6` (`p9`, `p10` có `< 5` điểm LiDAR) và hộp bay lệch mặt đất `E2` (`p5` có đáy cao hơn `ground_z` `+0,42 m`)** · Một lỗi nó bỏ sót: **Vật thật bị che khuất mà model không sinh hộp `E5` (`m1` là `Cyclist` bị `Car` `p1` che một phần ở `15,0 m`, `m2` là `Pedestrian` trên vỉa hè) và hộp `Cyclist` `p6` bị quay ngược hướng `180°` (`E1`) khi đứng tách khỏi luồng ô tô.**

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---:|---|
| s01f02 | p1 | Car | 0,89 | Cự ly gần `8,9 m`, mật độ điểm LiDAR dày đặc ôm rõ góc chữ L thân xe, đáy khớp mặt đường và kích thước `4,18×1,76×1,51 m` nằm gọn trong Bảng 4.3 |
| s01f02 | p2 | Car | 0,84 | Cự ly `15,0 m` không bị che khuất (`occluded=0`), điểm phản xạ rõ cả nắp capo lẫn mui xe, độ tin cậy cao `> 0,80` |
| s01f02 | p4 | Cyclist | 0,71 | Cự ly gần `12,9 m`, cụm điểm người lái và hai bánh xe liên tục, hướng `yaw` thẳng theo làn di chuyển |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---:|---|
| s01f02 | p9 | Car | 0,21 | Cự ly xa `36,2 m`, `pp_score` rất thấp (`0,21`), bên trong hộp rỗng điểm mặt xe thực tế (nhiễu lùm cây ven đường tạo hộp ma `E6`) |
| s01f02 | p10 | Cyclist | 0,24 | Cự ly `30,0 m`, `pp_score = 0,24`, model nhận nhầm trụ/cọc dọc ven vỉa hè thành người đi xe đạp (`E6`) |
| s01f02 | p6 | Cyclist | 0,46 | Bị che khuất (`occluded=1`) ở `18,2 m`, điểm LiDAR thưa và đối xứng khiến PointPillars đoán ngược đầu–đuôi `180°` (`E1`) |

Tôi tin model ở **lớp `Car` không bị che khuất trong cự ly `< 25 m` có `pp_score >= 0,70`** vì **100% các hộp thuộc nhóm này trên frame đối chiếu (`p1, p2, p3, p7`) đều trùng khớp BEV IoU `> 0,80` với Day 24 v1 và không phát sinh công chỉnh sửa (`kept`)**.

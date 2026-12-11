# TEAM · Day 25

- Mã nhóm: T052
- Lớp: L2A

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 202603160 | Nguyễn Khoa Minh | P1 | Phụ trách script (`batch_checks.py`, `fix_lot.py`), máy chung giữ đủ 6 lô (2A202603160) |
| 202603156 | Vũ Thị Nhung | P2 | Phụ trách hướng dẫn, kế hoạch (`audit_plan.md`), nhật ký mở/sửa box, báo cáo lỗi model và phiếu lỗi (2A202603156) |
| 202603193 | Cao Thị Thúy Hiền | P3 | Phụ trách QC ≥ 60 box (`qc.csv`), quyết định (`decision.md`, `diagnosis.json`), nhắc giờ và slide (2A202603193) |

## Chia vòng

**Nhóm 3 người**

| Vòng | P1 | P2 | P3 |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5, lo6 |
| 2 · Mở box và sửa | lo5, lo6 | lo1, lo2 | lo3, lo4 |
| 3 · Xác minh sau sửa | lo3, lo4 | lo5, lo6 | lo1, lo2 |

**Nhóm 4 người**

| Vòng | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P2 (Vũ Thị Nhung) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P1 (Nguyễn Khoa Minh) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P2 (Vũ Thị Nhung) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P3 (Cao Thị Thúy Hiền) |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | P3 (Cao Thị Thúy Hiền) kiêm nhiệm (nhóm 3 người) |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.

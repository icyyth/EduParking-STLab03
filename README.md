# STLab03 – Unit Testing & Assertions (Assignment): EduParking

- Sinh viên: `23110164 – Lương Thị Thu Huyền`
- Môn: Software Testing · Python 3 · pytest · Google Colab
- Notebook đã chạy (còn output): `23110164_LuongThiThuHuyen_STLab03.ipynb`

Bài làm kiểm thử ứng dụng **EduParking** (bãi giữ xe: `is_valid_plate`, `parked_hours`, `parking_fee`, `occupancy_rate`, `ParkingLot`) theo quy trình **Requirement → Test data → Unit test → Test Report v1 → Defect → Fix & Regression (v2) → Coverage & Mutant**.

## Kết quả

| | Executed | PASS | FAIL | BLOCKED | Pass rate | REQ covered | Line cov | Branch cov |
|---|---|---|---|---|---|---|---|---|
| **v1** (`parking_app_v1.py`, chưa sửa) | 96 | 86 | 10 | 0 | 89,6% | 12/12 | 100% | 100% |
| **v2** (`parking_app.py`, đã sửa) | 96 | 96 | 0 | 0 | 100% | 12/12 | 100% | 100% |

- 96 test: 22 positive, 35 negative, 39 edge; 12/12 requirement, không có UNMAPPED.
- 10 test FAIL ở v1 quy về **4 defect** (chi tiết: `docs/defect_reports.md`):

| Defect | REQ | Lỗi | Severity |
|---|---|---|---|
| DEF-01 | REQ-02 (kéo theo REQ-10) | `parked_hours`: `minutes // 60 + 1` tính 2 giờ cho đúng 60 phút | Major |
| DEF-02 | REQ-06 | `can_enter`: `<=` thay vì `<` ở ngưỡng nợ 100.000 | Major |
| DEF-03 | REQ-09 | `check_in`: tăng `occupied` trước khi kiểm tra `ALREADY_INSIDE` | Critical |
| DEF-04 | REQ-12 | `check_out`: ghi `revenue` trước khi cộng phụ thu mất vé | Critical |

- Mutant trên v2: 10 bản hỏng, 9 bị phát hiện (killed); M10 (`>=` → `==`) là mutant tương đương trong miền hợp lệ (xem report PDF mục 8).
- Hồi quy v1 → v2: 0 test PASS chuyển thành FAIL; 10 test FAIL chuyển thành PASS; không sửa dòng nào trong file test.

## Cấu trúc thư mục

```
parking_app.py            # EduParking v2 (đã sửa)
parking_app_v1.py         # EduParking v1 gốc (bằng chứng, dùng cho report v1)
test_functions.py         # REQ-01 … REQ-05 (hàm thuần)
test_parking.py           # REQ-04 (check-in), REQ-06 … REQ-12 (ParkingLot, có state)
test_report.py            # Sinh Test Report (dùng nguyên file của giảng viên)
make_report.py            # Gọi build_report cho 12 requirement
test_first.py             # Unit test đầu tiên (AAA)
demo_*.py                 # Các demo: isolation, setup/teardown, coverage, mutant, code review A-D, BLOCKED
reports/v1, reports/v2    # Excel, HTML (dashboard + pytest-html), CSV, XML, PNG, coverage.json, log
demo_reports/             # Bằng chứng cho Problem Solving 3.7 và demo BLOCKED
docs/                     # Bảng test data (CSV), defect report, ảnh minh chứng
23110164_LuongThiThuHuyen_STLab03.ipynb
```

## Chạy lại từ môi trường sạch

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1) Chạy test trên bản đã sửa (v2): 96 passed
python -m pytest -p no:cacheprovider test_functions.py test_parking.py -q

# 2) Chạy lại test trên v1 (bằng chứng: 10 failed, 86 passed)
mkdir _v1 && cp parking_app_v1.py _v1/parking_app.py && cp test_functions.py test_parking.py _v1/
(cd _v1 && python -m pytest -p no:cacheprovider test_functions.py test_parking.py -q)

# 3) Sinh lại Test Report cho phiên bản parking_app.py hiện tại (v2)
python make_report.py "EduParking v2" reports/rerun
```

Hoặc mở notebook trên Google Colab và chạy lần lượt từ trên xuống (notebook tự cài thư viện, tạo lại toàn bộ file trong thư mục `stlab03_work`).

## Quy ước

- Tên lớp `TestReqNN…` → requirement; tên hàm `test_positive_ / test_negative_ / test_edge_…` → loại test (Test Report dựa vào quy ước này).
- Expected tính tay từ requirement (cột "suy ra từ requirement" trong `docs/test_data.csv`), không lấy từ output ứng dụng; không dùng mock hay pytest fixture.
- Không chứa mật khẩu hay token.

# Defect report – EduParking v1 (STLab03)

Nguồn: `reports/v1/test_execution.csv`. Mọi FAIL đã qua ba câu hỏi xác nhận: (1) expected đúng requirement, (2) chạy riêng test vẫn FAIL, (3) dữ liệu setup đúng.

## DEF-01 – `parked_hours` tính 2 giờ cho đúng 60 phút
| Field | Nội dung |
|---|---|
| Trace | REQ-02 (kéo theo REQ-10). TC-017 `test_edge_hour_boundaries[60-1]`, TC-019 `test_edge_hour_boundaries[120-2]`, TC-021 `test_edge_exactly_60_minutes_across_midnight`; TC-084 (REQ-10) `test_edge_fee_around_end_of_first_package[120-20000]` |
| Reproduce | `parked_hours(datetime(2026,3,1,8,0), datetime(2026,3,1,9,0))`; hoặc xe CAR gửi đúng 120 phút rồi `check_out` |
| Expected vs Actual | Expected 1 giờ; actual 2 giờ. Với 120 phút: expected 2 giờ, phí 20.000; actual 3 giờ, phí 30.000 |
| Root cause | `parked_hours`: `return minutes // 60 + 1`. Phép chia nguyên cộng 1 làm các mốc tròn giờ (60, 120, 180 phút…) bị tính dôi một giờ; đúng ra là làm tròn LÊN (`ceil`) với tối thiểu 1 giờ |
| Severity / Priority | Major / P2. Thu dôi phí ở đúng các mốc tròn giờ nằm trên ranh giới gói giá; không làm hỏng dữ liệu |
| Fix & regression | `return max(1, math.ceil(seconds / 3600))`. Chạy lại toàn bộ 96 test: 96 PASS |

## DEF-02 – `can_enter` cho xe nợ đúng 100.000đ vào bãi
| Field | Nội dung |
|---|---|
| Trace | REQ-06. TC-058 `test_edge_debt_around_100000[100000-False]`, TC-062 `test_edge_check_in_with_debt_100000_raises_not_allowed` |
| Reproduce | `lot.debts["59A-12345"] = 100_000`; `lot.can_enter("59A-12345")` hoặc `lot.check_in(...)` |
| Expected vs Actual | Expected `False` / `NOT_ALLOWED`; actual `True` / không ném lỗi, xe vào bãi |
| Root cause | `can_enter`: `self.debts.get(plate, 0) <= DEBT_LIMIT`. Requirement: nợ phải DƯỚI 100.000 nên cần `<` |
| Severity / Priority | Major / P2. Lệch biên một giá trị; chính sách thu nợ bị nới lỏng |
| Fix & regression | Đổi `<=` thành `<`. 96 test PASS |

## DEF-03 – `check_in` tăng `occupied` trước khi kiểm tra ALREADY_INSIDE
| Field | Nội dung |
|---|---|
| Trace | REQ-09. TC-077 `test_negative_second_check_in_keeps_occupied` |
| Reproduce | `lot = ParkingLot(2)`; `check_in("59A-12345","CAR",t)` hai lần liên tiếp |
| Expected vs Actual | Lần 2 ném `ALREADY_INSIDE` và `occupied` giữ 1. Actual: ném đúng `ALREADY_INSIDE` nhưng `occupied` = 2 |
| Root cause | `check_in`: `self.occupied += 1` đứng TRƯỚC `if plate in self.inside: raise ...`. Ngoại lệ đúng che mất việc state đã bị sửa; test ngoại lệ (TC-076) vẫn PASS, chỉ test kiểm state mới phát hiện |
| Severity / Priority | Critical / P1. Mỗi lần nhân viên bấm trùng làm "rò" một chỗ; bãi báo đầy sai và REQ-05 tính sai tỉ lệ lấp đầy |
| Fix & regression | Chuyển `self.occupied += 1` xuống sau kiểm tra. 96 test PASS |

## DEF-04 – `check_out` không đưa phụ thu mất vé vào doanh thu
| Field | Nội dung |
|---|---|
| Trace | REQ-12. TC-092 `test_positive_revenue_includes_surcharge`, TC-094 `test_edge_surcharge_is_added_after_the_cap`, TC-095 `test_edge_surcharge_on_shortest_stay` |
| Reproduce | Xe CAR gửi 150 phút, `check_out(plate, t, lost_ticket=True)`, đọc `lot.revenue` |
| Expected vs Actual | Phí trả về 80.000 (đúng) nhưng `revenue` expected 80.000; actual 30.000 (thiếu 50.000) |
| Root cause | `check_out`: `self.revenue += fee` đứng TRƯỚC `fee += LOST_TICKET`; giá trị trả về có phụ thu còn doanh thu thì không |
| Severity / Priority | Critical / P1. Doanh thu bị khai thiếu 50.000đ mỗi lượt mất vé: sai tiền |
| Fix & regression | Cộng phụ thu trước rồi mới ghi `revenue`. 96 test PASS |

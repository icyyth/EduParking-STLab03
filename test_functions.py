"""Unit test cho PHẦN A của EduParking (REQ-01 đến REQ-05): các hàm thuần."""
from datetime import datetime, timedelta

import pytest

from parking_app import is_valid_plate, occupancy_rate, parked_hours, parking_fee

TIME_IN = datetime(2026, 3, 1, 8, 0)


def stay(minutes):
    """Giờ ra sau giờ vào `minutes` phút (âm = ra TRƯỚC giờ vào)."""
    return TIME_IN + timedelta(minutes=minutes)


class TestReq01PlateFormat:
    def test_positive_standard_plate_is_valid(self):
        assert is_valid_plate("59A-12345")

    @pytest.mark.parametrize("plate", [
        "",            # rỗng
        "59A12345",    # thiếu gạch nối
        "5A-12345",    # chỉ 1 số đầu
        "59a-12345",   # chữ thường
        "59A-1234",    # 4 số cuối
        "59A-123456",  # 6 số cuối
        "59AB-12345",  # 2 chữ cái
        "59A-1234X",   # chữ lẫn trong 5 số cuối
    ])
    def test_negative_wrong_format_is_invalid(self, plate):
        assert not is_valid_plate(plate)

    @pytest.mark.parametrize("plate", ["00A-00000", "99Z-99999"])
    def test_edge_smallest_and_largest_plate_are_valid(self, plate):
        assert is_valid_plate(plate)


class TestReq02ParkedHours:
    @pytest.mark.parametrize("minutes, expected", [(90, 2), (150, 3)])
    def test_positive_round_up_to_next_hour(self, minutes, expected):
        assert parked_hours(TIME_IN, stay(minutes)) == expected

    @pytest.mark.parametrize("minutes, expected", [
        (0, 1),     # vào ra cùng lúc: tối thiểu 1 giờ
        (1, 1),
        (59, 1),
        (60, 1),    # đúng 60 phút tính 1 giờ
        (61, 2),    # vượt 1 phút sang giờ thứ 2
        (120, 2),   # đúng 120 phút tính 2 giờ
        (121, 3),
    ])
    def test_edge_hour_boundaries(self, minutes, expected):
        assert parked_hours(TIME_IN, stay(minutes)) == expected

    def test_edge_exactly_60_minutes_across_midnight(self):
        time_in, time_out = datetime(2026, 2, 28, 23, 30), datetime(2026, 3, 1, 0, 30)
        assert parked_hours(time_in, time_out) == 1

    @pytest.mark.parametrize("minutes", [-1, -60])
    def test_negative_time_out_before_time_in_raises(self, minutes):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(TIME_IN, stay(minutes))


class TestReq03MotorbikeFee:
    @pytest.mark.parametrize("hours, expected", [(6, 9_000), (10, 17_000)])
    def test_positive_fee_after_first_package(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

    @pytest.mark.parametrize("hours, expected", [
        (1, 5_000),     # mép dưới
        (4, 5_000),     # giờ cuối của gói đầu
        (5, 7_000),     # giờ thêm đầu tiên
        (16, 29_000),   # ngay dưới trần
        (17, 30_000),   # 31.000 bị cắt về trần
        (18, 30_000),   # vượt trần
    ])
    def test_edge_package_and_cap_boundaries(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_hours_below_one_raise(self, hours):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("MOTORBIKE", hours)


class TestReq04CarFee:
    @pytest.mark.parametrize("hours, expected", [(5, 50_000), (10, 100_000)])
    def test_positive_fee_after_first_package(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    @pytest.mark.parametrize("hours, expected", [
        (1, 20_000),    # mép dưới
        (2, 20_000),    # giờ cuối của gói đầu
        (3, 30_000),    # giờ thêm đầu tiên
        (19, 190_000),  # ngay dưới trần
        (20, 200_000),  # chạm đúng trần
        (21, 200_000),  # 210.000 bị cắt về trần
    ])
    def test_edge_package_and_cap_boundaries(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    @pytest.mark.parametrize("vehicle", ["TRUCK", "car", ""])
    def test_negative_unknown_vehicle_raises(self, vehicle):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee(vehicle, 1)

    def test_negative_zero_hours_raises(self):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("CAR", 0)


class TestReq05OccupancyRate:
    @pytest.mark.parametrize("occupied, capacity, expected", [
        (1, 3, 33.3333), (2, 3, 66.6667), (3, 8, 37.5),
    ])
    def test_positive_rate_is_float(self, occupied, capacity, expected):
        assert occupancy_rate(occupied, capacity) == pytest.approx(expected, abs=1e-4)

    @pytest.mark.parametrize("capacity", [0, -1])
    def test_negative_capacity_not_positive_raises(self, capacity):
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(5, capacity)

    @pytest.mark.parametrize("occupied, capacity, expected", [
        (0, 10, 0),      # bãi trống
        (10, 10, 100),   # bãi đầy
        (1, 1, 100),     # sức chứa nhỏ nhất hợp lệ
    ])
    def test_edge_empty_full_and_smallest_capacity(self, occupied, capacity, expected):
        assert occupancy_rate(occupied, capacity) == pytest.approx(expected)

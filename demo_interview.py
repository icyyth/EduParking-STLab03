
import pytest
from datetime import datetime

from parking_app import ParkingLot, parking_fee

IN = datetime(2026, 3, 1, 8, 0)


def parking_fee_not_raising(vehicle, hours):       # hàm KHÔNG ném lỗi dù loại xe sai
    return 0


# A --- không bao giờ đỏ
def test_a_bad_never_red():
    try:
        parking_fee_not_raising("TRUCK", 1)
    except ValueError:
        assert True


def test_a_good_goes_red_when_no_error():
    with pytest.raises(ValueError, match="INVALID_VEHICLE"):
        parking_fee_not_raising("TRUCK", 1)


# B --- hai lệnh trong pytest.raises, biển số 59A-1111 sai dạng
def test_b_bad_same_plate():
    lot = ParkingLot(2)
    with pytest.raises(ValueError):
        lot.check_in("59A-1111", "CAR", IN)
        lot.check_in("59A-1111", "CAR", IN)


def test_b_good_same_plate():
    lot = ParkingLot(2)
    lot.check_in("59A-11111", "CAR", IN)
    with pytest.raises(ValueError, match="ALREADY_INSIDE"):
        lot.check_in("59A-11111", "CAR", IN)
    assert lot.occupied == 1


# C --- expected chép lại công thức của code
def buggy_motorbike_fee(hours):                    # ứng dụng sai hệ số: 3.000 thay vì 2.000
    return 5_000 + max(0, hours - 4) * 3_000


def test_c_bad_expected_copied_from_code():
    hours = 6
    expected = 5_000 + max(0, hours - 4) * 3_000   # chép lại công thức sai
    assert buggy_motorbike_fee(hours) == expected


def test_c_good_expected_from_requirement():
    assert buggy_motorbike_fee(6) == 9_000         # 5.000 + 2 x 2.000 tính tay


from datetime import datetime

from parking_app import ParkingLot

lot = ParkingLot(1)          # dùng chung cho cả hai test -> sai
TIME_IN = datetime(2026, 3, 1, 8, 0)


def test_check_in_makes_lot_full():
    lot.check_in("59A-12345", "CAR", TIME_IN)
    assert lot.occupied == 1


def test_new_lot_is_empty():
    assert lot.occupied == 0

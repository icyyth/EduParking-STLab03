
import pytest

from parking_app import occupancy_rate, parked_hours, parking_fee


def test_runs_every_line_of_parking_fee():
    assert parking_fee("MOTORBIKE", 1) == 5_000
    assert parking_fee("CAR", 3) == 30_000
    with pytest.raises(ValueError):
        parking_fee("TRUCK", 1)
    with pytest.raises(ValueError):
        parking_fee("CAR", 0)

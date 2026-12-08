
import pytest

from parking_app import parking_fee


def test_runs_every_line_of_parking_fee():
    assert parking_fee("MOTORBIKE", 1) == 5_000
    assert parking_fee("CAR", 3) == 30_000
    with pytest.raises(ValueError):
        parking_fee("TRUCK", 1)
    with pytest.raises(ValueError):
        parking_fee("CAR", 0)


@pytest.mark.parametrize("vehicle, hours, expected", [("MOTORBIKE", 17, 30_000), ("CAR", 21, 200_000)])
def test_edge_cap_is_applied(vehicle, hours, expected):
    assert parking_fee(vehicle, hours) == expected


from parking_app import occupancy_rate, parking_fee


def test_runs_everything_but_checks_nothing():
    parking_fee("CAR", 3)
    parking_fee("CAR", 30)
    occupancy_rate(1, 3)
    try:
        parking_fee("TRUCK", 1)
    except ValueError:
        pass

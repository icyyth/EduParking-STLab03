
from parking_app import parking_fee


def test_wrong_expected_on_purpose():
    assert parking_fee("MOTORBIKE", 5) == 5_000      # cố tình sai: đúng phải là 7_000

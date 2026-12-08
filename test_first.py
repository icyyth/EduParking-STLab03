
from datetime import datetime

from parking_app import parking_fee


def test_motorbike_fifth_hour_costs_7000():
    hours = 5                                   # Arrange
    fee = parking_fee("MOTORBIKE", hours)       # Act
    assert fee == 7_000                         # Assert: 5.000 (4 giờ đầu) + 1 x 2.000

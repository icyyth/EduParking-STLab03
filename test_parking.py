"""Unit test cho PHẦN B của EduParking (REQ-06 đến REQ-12): lớp ParkingLot có state."""
from datetime import datetime, timedelta

import pytest

from parking_app import ParkingLot

TIME_IN = datetime(2026, 3, 1, 8, 0)
PLATE = "59A-12345"
OTHER_PLATE = "51B-54321"


def after(minutes):
    """Giờ ra sau giờ vào TIME_IN `minutes` phút."""
    return TIME_IN + timedelta(minutes=minutes)


class ParkingCase:
    """Setup/Teardown dùng chung: mỗi test nhận một bãi xe MỚI (sức chứa 3, đang trống)."""

    def setup_method(self):
        self.lot = ParkingLot(3)

    def teardown_method(self):
        self.lot.inside.clear()


class TestReq06EligibleToEnter(ParkingCase):
    def test_positive_valid_plate_without_debt_can_enter(self):
        assert self.lot.can_enter(PLATE)

    def test_negative_invalid_plate_cannot_enter(self):
        assert not self.lot.can_enter("59a-12345")

    def test_negative_blacklisted_plate_cannot_enter(self):
        self.lot.blacklist.add(PLATE)
        assert not self.lot.can_enter(PLATE)

    @pytest.mark.parametrize("debt, expected", [
        (99_999, True), (100_000, False), (100_001, False),
    ])
    def test_edge_debt_around_100000(self, debt, expected):
        self.lot.debts[PLATE] = debt
        assert self.lot.can_enter(PLATE) is expected

    def test_negative_check_in_invalid_plate_raises_not_allowed(self):
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in("59A-1111", "CAR", TIME_IN)
        assert self.lot.occupied == 0

    def test_negative_check_in_blacklisted_plate_raises_not_allowed(self):
        self.lot.blacklist.add(PLATE)
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(PLATE, "CAR", TIME_IN)
        assert self.lot.inside == {}

    def test_edge_check_in_with_debt_100000_raises_not_allowed(self):
        self.lot.debts[PLATE] = 100_000
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(PLATE, "CAR", TIME_IN)
        assert self.lot.occupied == 0

    def test_edge_not_allowed_is_checked_before_vehicle_type(self):
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in("bad-plate", "TRUCK", TIME_IN)


class TestReq04InvalidVehicleOnCheckIn(ParkingCase):
    """REQ-04: loại xe khác báo INVALID_VEHICLE cả khi check-in."""

    def test_negative_unknown_vehicle_check_in_raises(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(PLATE, "TRUCK", TIME_IN)

    def test_negative_unknown_vehicle_check_in_keeps_state(self):
        with pytest.raises(ValueError):
            self.lot.check_in(PLATE, "TRUCK", TIME_IN)
        assert self.lot.occupied == 0
        assert self.lot.inside == {}


class TestReq07CheckInSuccess(ParkingCase):
    def test_positive_occupied_increases_by_one(self):
        self.lot.check_in(PLATE, "CAR", TIME_IN)
        assert self.lot.occupied == 1

    @pytest.mark.parametrize("vehicle", ["MOTORBIKE", "CAR"])
    def test_positive_vehicle_is_recorded(self, vehicle):
        self.lot.check_in(PLATE, vehicle, TIME_IN)
        assert self.lot.inside[PLATE] == (vehicle, TIME_IN)

    def test_positive_two_different_plates_are_counted(self):
        self.lot.check_in(PLATE, "CAR", TIME_IN)
        self.lot.check_in(OTHER_PLATE, "MOTORBIKE", TIME_IN)
        assert self.lot.occupied == 2
        assert set(self.lot.inside) == {PLATE, OTHER_PLATE}

    def test_edge_last_free_slot_can_be_used(self):
        lot = ParkingLot(1)
        lot.check_in(PLATE, "CAR", TIME_IN)
        assert lot.occupied == 1


class TestReq08LotFull(ParkingCase):
    def setup_method(self):
        super().setup_method()
        self.lot = ParkingLot(1)                       # bãi 1 chỗ
        self.lot.check_in(PLATE, "CAR", TIME_IN)       # đã đầy

    def test_negative_full_lot_raises_lot_full(self):
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(OTHER_PLATE, "MOTORBIKE", TIME_IN)

    def test_negative_full_lot_keeps_state(self):
        with pytest.raises(ValueError):
            self.lot.check_in(OTHER_PLATE, "MOTORBIKE", TIME_IN)
        assert self.lot.occupied == 1
        assert set(self.lot.inside) == {PLATE}

    def test_edge_lot_full_only_after_last_slot_taken(self):
        lot = ParkingLot(2)
        lot.check_in(PLATE, "CAR", TIME_IN)
        lot.check_in(OTHER_PLATE, "MOTORBIKE", TIME_IN)
        assert lot.occupied == 2
        with pytest.raises(ValueError, match="LOT_FULL"):
            lot.check_in("52C-11111", "CAR", TIME_IN)

    def test_edge_zero_capacity_lot_is_always_full(self):
        lot = ParkingLot(0)
        with pytest.raises(ValueError, match="LOT_FULL"):
            lot.check_in(PLATE, "CAR", TIME_IN)

    def test_edge_lot_full_is_checked_before_already_inside(self):
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(PLATE, "CAR", TIME_IN)


class TestReq09AlreadyInside(ParkingCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "CAR", TIME_IN)       # xe đã ở trong bãi

    def test_negative_second_check_in_raises_already_inside(self):
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(PLATE, "CAR", after(30))

    def test_negative_second_check_in_keeps_occupied(self):
        with pytest.raises(ValueError):
            self.lot.check_in(PLATE, "CAR", after(30))
        assert self.lot.occupied == 1

    def test_negative_second_check_in_keeps_original_record(self):
        with pytest.raises(ValueError):
            self.lot.check_in(PLATE, "MOTORBIKE", after(30))
        assert self.lot.inside[PLATE] == ("CAR", TIME_IN)

    def test_edge_same_plate_can_enter_again_after_check_out(self):
        self.lot.check_out(PLATE, after(60))
        self.lot.check_in(PLATE, "CAR", after(120))
        assert self.lot.occupied == 1


class TestReq10CheckOut(ParkingCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "CAR", TIME_IN)       # xe CAR vào lúc 08:00 (ở 150 phút = tính 3 giờ)

    def test_positive_returns_fee_of_three_billed_hours(self):
        assert self.lot.check_out(PLATE, after(150)) == 30_000

    def test_positive_occupied_decreases_and_vehicle_removed(self):
        self.lot.check_out(PLATE, after(150))
        assert self.lot.occupied == 0
        assert PLATE not in self.lot.inside

    def test_positive_revenue_equals_fee(self):
        fee = self.lot.check_out(PLATE, after(150))
        assert self.lot.revenue == fee == 30_000

    def test_positive_revenue_accumulates_over_check_outs(self):
        self.lot.check_in(OTHER_PLATE, "MOTORBIKE", TIME_IN)
        self.lot.check_out(PLATE, after(150))              # 30.000
        self.lot.check_out(OTHER_PLATE, after(150))        # 5.000
        assert self.lot.revenue == 35_000

    @pytest.mark.parametrize("minutes, fee", [(120, 20_000), (121, 30_000)])
    def test_edge_fee_around_end_of_first_package(self, minutes, fee):
        assert self.lot.check_out(PLATE, after(minutes)) == fee

    def test_negative_time_out_before_time_in_raises_and_keeps_state(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            self.lot.check_out(PLATE, after(-30))
        assert self.lot.occupied == 1
        assert self.lot.inside[PLATE] == ("CAR", TIME_IN)
        assert self.lot.revenue == 0


class TestReq11CheckOutNotInside(ParkingCase):
    def test_negative_never_checked_in_raises_not_inside(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE, after(60))

    def test_negative_second_check_out_raises_not_inside(self):
        self.lot.check_in(PLATE, "CAR", TIME_IN)
        self.lot.check_out(PLATE, after(60))
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE, after(90))

    def test_negative_not_inside_keeps_state(self):
        with pytest.raises(ValueError):
            self.lot.check_out(PLATE, after(60))
        assert self.lot.occupied == 0
        assert self.lot.revenue == 0

    def test_negative_other_plate_does_not_affect_vehicle_inside(self):
        self.lot.check_in(PLATE, "CAR", TIME_IN)
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(OTHER_PLATE, after(60))
        assert self.lot.occupied == 1
        assert PLATE in self.lot.inside


class TestReq12LostTicket(ParkingCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "CAR", TIME_IN)       # xe CAR vào lúc 08:00 (ở 150 phút = tính 3 giờ)

    def test_positive_fee_includes_surcharge(self):
        assert self.lot.check_out(PLATE, after(150), lost_ticket=True) == 80_000

    def test_positive_revenue_includes_surcharge(self):
        self.lot.check_out(PLATE, after(150), lost_ticket=True)
        assert self.lot.revenue == 80_000

    def test_positive_no_surcharge_when_ticket_is_kept(self):
        fee = self.lot.check_out(PLATE, after(150), lost_ticket=False)
        assert fee == 30_000
        assert self.lot.revenue == 30_000

    def test_edge_surcharge_is_added_after_the_cap(self):
        fee = self.lot.check_out(PLATE, after(21 * 60 - 30), lost_ticket=True)   # 21 giờ
        assert fee == 250_000
        assert self.lot.revenue == 250_000

    def test_edge_surcharge_on_shortest_stay(self):
        lot = ParkingLot(1)
        lot.check_in(OTHER_PLATE, "MOTORBIKE", TIME_IN)
        assert lot.check_out(OTHER_PLATE, after(10), lost_ticket=True) == 55_000
        assert lot.revenue == 55_000

    def test_negative_lost_ticket_for_vehicle_not_inside_raises(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(OTHER_PLATE, after(60), lost_ticket=True)
        assert self.lot.revenue == 0

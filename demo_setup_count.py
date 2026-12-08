
import pytest

calls = {"setup": 0, "teardown": 0}


class TestCount:
    def setup_method(self):
        calls["setup"] += 1
        print(f"  setup_method    lần {calls['setup']}")

    def teardown_method(self):
        calls["teardown"] += 1
        print(f"  teardown_method lần {calls['teardown']}")

    def test_a(self): pass
    def test_b(self): pass
    def test_c(self): pass

    @pytest.mark.parametrize("n", [1, 2])
    def test_d_parametrized(self, n): pass

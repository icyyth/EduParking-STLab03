
import pytest


class TestReq99Demo:
    def setup_method(self):
        if self.__class__.__name__ == "TestReq99Demo":
            raise RuntimeError("setup lỗi -> element <error> -> BLOCKED")

    def test_positive_never_runs(self):
        assert True


class TestReq98Demo:
    def test_positive_assertion_fails(self):
        assert 1 == 2                               # <failure> -> FAIL

    @pytest.mark.skip(reason="bỏ qua -> <skipped> -> BLOCKED")
    def test_edge_skipped(self):
        assert True

    def test_negative_passes(self):
        assert True

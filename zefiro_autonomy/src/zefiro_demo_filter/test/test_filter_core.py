from zefiro_demo_filter.filter_core import vote_clearance


def test_agreed_two_of_three():
    val, agreeing, total, status = vote_clearance([5.0, 5.0, 0.7])
    assert val == 5.0
    assert (agreeing, total) == (2, 3)
    assert status == 'agreed'


def test_agreed_three_of_three():
    val, agreeing, total, status = vote_clearance([2.0, 2.0, 2.05])
    assert val == 2.02
    assert (agreeing, total) == (3, 3)
    assert status == 'agreed'


def test_single_valid_sensor_returns_mismatch():
    val, agreeing, total, status = vote_clearance([-1.0, -1.0, 4.56])
    assert val == -1.0
    assert (agreeing, total) == (0, 3)
    assert status == 'mismatch'


def test_all_disagree_returns_mismatch():
    val, agreeing, total, status = vote_clearance([1.0, 3.0, 5.5])
    assert val == -1.0
    assert (agreeing, total) == (0, 3)
    assert status == 'mismatch'
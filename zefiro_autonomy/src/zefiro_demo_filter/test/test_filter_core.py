from zefiro_demo_filter.filter_core import vote_clearance


def test_consensus_two_of_three():
    val, agreeing, total, reason = vote_clearance([5.0, 5.0, 0.7])
    assert val == 5.0
    assert (agreeing, total) == (2, 3)
    assert reason == 'consenso'


def test_consensus_three_of_three():
    val, agreeing, total, reason = vote_clearance([2.0, 2.0, 2.05])
    assert val == 2.02
    assert (agreeing, total) == (3, 3)
    assert reason == 'consenso'


def test_ignores_invalid_sensor():
    val, agreeing, total, reason = vote_clearance([2.0, 2.0, -1.0])
    assert val == 2.0
    assert (agreeing, total) == (2, 3)
    assert reason == 'consenso'


def test_all_sensors_invalid():
    val, agreeing, total, reason = vote_clearance([-1.0, -1.0, None])
    assert val == -1.0
    assert (agreeing, total) == (0, 3)
    assert reason == 'nessun_sensore_valido'
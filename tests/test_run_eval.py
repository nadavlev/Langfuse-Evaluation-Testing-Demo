from run_eval import CI_GATE_THRESHOLD, compute_exit_code


def test_compute_exit_code_below_threshold_fails():
    scores = [0.75] * 4  # mean 0.75, below CI_GATE_THRESHOLD (0.8)
    assert compute_exit_code(scores) == 1


def test_compute_exit_code_above_threshold_passes():
    scores = [0.85] * 4  # mean 0.85, above CI_GATE_THRESHOLD (0.8)
    assert compute_exit_code(scores) == 0


def test_compute_exit_code_at_exact_threshold_passes():
    assert compute_exit_code([CI_GATE_THRESHOLD]) == 0

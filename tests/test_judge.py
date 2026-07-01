from judge import score_output


def test_score_output_passing_case():
    score = score_output(
        question="What is the capital of France?",
        output="The capital of France is Paris.",
        expected_keywords=["Paris"],
        min_length=15,
    )
    assert score == 1.0


def test_score_output_missing_keyword():
    score = score_output(
        question="What is the capital of France?",
        output="I don't have information about that.",
        expected_keywords=["Paris"],
        min_length=15,
    )
    assert score == 0.0


def test_score_output_keyword_present_but_too_short():
    score = score_output(
        question="What is the capital of France?",
        output="Paris.",
        expected_keywords=["Paris"],
        min_length=15,
    )
    assert score == 0.5

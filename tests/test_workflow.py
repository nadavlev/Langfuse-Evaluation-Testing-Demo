from workflow import FALLBACK_ANSWER, answer_question


def test_answer_question_returns_string_for_known_question():
    answer = answer_question("What is the capital of France?")
    assert isinstance(answer, str)
    assert "Paris" in answer


def test_answer_question_returns_fallback_for_unknown_question():
    answer = answer_question("What is your favorite color?")
    assert answer == FALLBACK_ANSWER


def test_answer_question_is_callable_and_traced_without_credentials(monkeypatch):
    # answer_question is decorated with @observe; it must work (return a
    # string, no exception) even with no Langfuse credentials configured -
    # the SDK disables itself and traces become no-ops.
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)

    answer = answer_question("What is 2 + 2?")
    assert isinstance(answer, str)
    assert len(answer) > 0

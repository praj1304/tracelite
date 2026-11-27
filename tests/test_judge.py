from app.judge import fallback_score, parse_judgement


def test_parse_judgement_handles_extra_text():
    text = 'Sure! {"score": 4, "reason": "relevant"} Hope that helps'
    score, reason = parse_judgement(text)
    assert score == 4
    assert reason == "relevant"


def test_parse_judgement_clamps_score():
    score, _ = parse_judgement('{"score": 9, "reason": "x"}')
    assert score == 5


def test_fallback_prefers_relevant_answer():
    q = "how do I reset my password"
    good, _ = fallback_score(q, "to reset your password open settings")
    bad, _ = fallback_score(q, "please check our website")
    assert good > bad


def test_judge_run_scores_spans(client, make_trace, monkeypatch):
    monkeypatch.delenv("JUDGE_API_URL", raising=False)
    trace_id = make_trace(
        question="how do I reset my password",
        answer="open settings to reset your password",
    )
    assert client.post("/judge/run?limit=200").json()["judged"] >= 1
    span = client.get("/traces/" + str(trace_id)).json()["spans"][0]
    assert span["quality_score"] is not None

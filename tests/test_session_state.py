from utils.session import reset_interview_state


def test_reset_interview_state_clears_demo_session_but_preserves_access_state():
    state = {
        "auth_user": {"email": "candidate@example.com", "name": "Candidate"},
        "demo_access": True,
        "interview": object(),
        "profile": object(),
        "evaluations": [],
        "score": 0,
        "interview_report": object(),
        "demo_testing_outcome": True,
        "screen": "score",
        "setup_step": "mode",
        "answer_q1": "old demo response",
        "failed_answer_q2": "old failed response",
        "text_interview_deadline_demo-session": 123,
        "auth_mode": "login",
    }

    reset_interview_state(state)

    assert state["screen"] == "setup"
    assert state["auth_user"]["email"] == "candidate@example.com"
    assert state["demo_access"] is True
    assert state["auth_mode"] == "login"
    assert "interview" not in state
    assert "score" not in state
    assert "interview_report" not in state
    assert "demo_testing_outcome" not in state
    assert "answer_q1" not in state
    assert "failed_answer_q2" not in state
    assert "text_interview_deadline_demo-session" not in state

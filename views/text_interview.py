import time

import streamlit as st
import streamlit.components.v1 as components

from components.sofia import (
    AVATAR,
    candidate_message,
    message as sofia_message,
    typing_indicator,
)
from services.groq_service import GroqService
from services.interview_service import InterviewService
from services.evaluation_service import EvaluationService


INTERVIEW_DURATION_SECONDS = 20 * 60


def rerun():
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def _complete_timed_out_interview(session, evaluations: list) -> None:
    turn_ids = {turn.question_id for turn in session.turns}
    evaluation_ids = {evaluation.question_id for evaluation in evaluations}
    zero_payload = {
        "dimension_ratings": {},
        "feedback": "No answer was submitted before the interview timer expired.",
        "improved_answer_outline": (
            "Answer the question directly, explain your reasoning, and include "
            "a relevant example."
        ),
    }

    for question in session.questions:
        if question.question_id not in turn_ids:
            InterviewService.commit_answer(
                session,
                question.question_id,
                "",
                skipped=True,
            )
        if question.question_id not in evaluation_ids:
            evaluations.append(
                EvaluationService.evaluate_payload(question.question_id, zero_payload)
            )

    session.current_index = len(session.questions)
    session.state = "Evaluating"


def _deadline_key(session) -> str:
    return f"text_interview_deadline_{session.session_id}"


@st.fragment(run_every=1)
def _render_interview_timer() -> None:
    session = st.session_state.interview
    deadline = st.session_state[_deadline_key(session)]
    remaining = max(0, int(deadline - time.time() + 0.999))
    minutes, seconds = divmod(remaining, 60)
    urgency = " urgent" if remaining <= 60 else ""
    st.markdown(
        '<div class="interview-timer' + urgency + '" role="timer">'
        f'<span>Time remaining</span><strong>{minutes:02d}:{seconds:02d}</strong></div>',
        unsafe_allow_html=True,
    )

    if remaining == 0:
        _complete_timed_out_interview(
            session,
            st.session_state.setdefault("evaluations", []),
        )
        st.session_state.screen = "evaluating"
        rerun()


def _render_clipboard_restrictions() -> None:
    components.html(
        """
        <script>
        const rootSelector = ".st-key-interview_stage";
        const parentDocument = window.parent.document;

        const preventClipboard = (event) => {
          event.preventDefault();
          event.stopImmediatePropagation();
        };

        const applyRestrictions = () => {
          const root = parentDocument.querySelector(rootSelector);
          if (!root) return;

          if (root.dataset.clipboardRestricted !== "true") {
            ["copy", "cut", "paste", "drop", "contextmenu"].forEach((name) => {
              root.addEventListener(name, preventClipboard, true);
            });
            root.addEventListener("keydown", (event) => {
              if ((event.ctrlKey || event.metaKey) &&
                  ["c", "x", "v"].includes(event.key.toLowerCase())) {
                preventClipboard(event);
              }
            }, true);
            root.dataset.clipboardRestricted = "true";
          }

          root.querySelectorAll("input, textarea").forEach((input) => {
            input.setAttribute("autocomplete", "off");
            input.setAttribute("autocorrect", "off");
            input.setAttribute("autocapitalize", "off");
            input.setAttribute("spellcheck", "false");
          });
        };

        applyRestrictions();
        new MutationObserver(applyRestrictions).observe(parentDocument.body, {
          childList: true,
          subtree: true
        });
        </script>
        """,
        height=0,
        scrolling=False,
    )


def render():
    session = st.session_state.interview
    if "evaluations" not in st.session_state:
        st.session_state.evaluations = []

    deadline_key = _deadline_key(session)
    if deadline_key not in st.session_state:
        st.session_state[deadline_key] = time.time() + INTERVIEW_DURATION_SECONDS
    if time.time() >= st.session_state[deadline_key]:
        _complete_timed_out_interview(session, st.session_state.evaluations)
        st.session_state.screen = "evaluating"
        rerun()
        return

    index = session.current_index
    total = len(session.questions)

    if index >= total:
        st.session_state.screen = "evaluating"
        rerun()
        return

    question = session.questions[index]
    st.session_state.setdefault("processing_answer", False)
    _render_clipboard_restrictions()

    with st.container(key="interview_stage"):
        st.markdown(
            f"""
            <div class="sofia-header">
              <div class="sofia-avatar">{AVATAR}</div>
              <div class="sofia-identity"><strong>Sofia</strong><span>Your AI interviewer · Online</span></div>
              <div class="interview-count">Question {index + 1} of {total}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container(key="interview_timer"):
            _render_interview_timer()

        with st.container(key="conversation_history"):
            typing_key = f"sofia_typed_question_{session.session_id}"
            show_typing = st.session_state.get(typing_key) != question.question_id
            if show_typing:
                st.session_state[typing_key] = question.question_id
                prompt_slot = st.empty()
                prompt_slot.markdown(typing_indicator(), unsafe_allow_html=True)
                time.sleep(1.2)
                prompt_slot.markdown(sofia_message(question.text), unsafe_allow_html=True)
            else:
                st.markdown(sofia_message(question.text), unsafe_allow_html=True)

        failed_answer_key = f"failed_answer_{question.question_id}"
        if st.session_state.get(failed_answer_key):
            st.markdown(
                candidate_message(st.session_state[failed_answer_key]),
                unsafe_allow_html=True,
            )
            retry = st.button("Retry sending response", key=f"retry_{question.question_id}")
        else:
            retry = False

        with st.container(key="text_reply_composer"):
            with st.form(
                f"response_form_{question.question_id}",
                enter_to_submit=True,
                border=False,
            ):
                answer_column, send_column = st.columns([1, 0.2], gap="small")
                with answer_column:
                    response_draft = st.text_input(
                        "Your response",
                        key=f"answer_{question.question_id}",
                        disabled=st.session_state.processing_answer,
                        placeholder="Reply to Sofia...",
                        label_visibility="collapsed",
                        autocomplete="off",
                    )
                with send_column:
                    send_response = st.form_submit_button(
                        "Send",
                        type="primary",
                        use_container_width=True,
                        disabled=st.session_state.processing_answer,
                    )

    if retry:
        answer = st.session_state[failed_answer_key]
    elif send_response:
        answer = response_draft
    else:
        answer = None

    if answer is not None:
        if not answer.strip():
            st.warning("Enter a response before sending.")
            return
        existing = InterviewService.committed_turn(session, question.question_id)
        if existing:
            st.info("This answer was already submitted.")
            return
        st.session_state.processing_answer = True
        st.session_state[failed_answer_key] = answer
        try:
            payload = EvaluationService.demo_answer_payload(
                answer,
                demo_access=bool(st.session_state.get("demo_access")),
                authenticated=bool(st.session_state.get("auth_user")),
            )
            if payload is None:
                payload = GroqService().evaluate_answer(question, answer)
            turn = InterviewService.commit_answer(
                session,
                question.question_id,
                answer,
            )
            turn.status = "committed"
            evaluation = EvaluationService.evaluate_payload(question.question_id, payload)
            if not any(item.question_id == evaluation.question_id for item in st.session_state.evaluations):
                st.session_state.evaluations.append(evaluation)
            st.session_state.pop(failed_answer_key, None)
            st.session_state.processing_answer = False
            rerun()
        except Exception as exc:
            st.session_state.processing_answer = False
            st.error(f"This turn could not be evaluated: {type(exc).__name__}. Your answer was preserved.")
            st.session_state.preserve_error = str(exc)


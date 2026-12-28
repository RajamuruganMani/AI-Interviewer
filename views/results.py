from html import escape

import streamlit as st

from services.evaluation_service import EvaluationService
from services.report_service import ReportService, coaching_label


def rerun():
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()


def render_evaluating():
    session = st.session_state.interview
    session.state = "Evaluating"
    evaluations = st.session_state.get("evaluations", [])
    result = EvaluationService.aggregate(session, evaluations)
    st.session_state.score = result[0] if result else None
    demo_testing_outcome = ReportService.is_demo_testing_outcome(
        session,
        demo_access=bool(st.session_state.get("demo_access")),
        authenticated=bool(st.session_state.get("auth_user")),
    )
    st.session_state.demo_testing_outcome = demo_testing_outcome
    st.session_state.interview_report = None
    if result and not demo_testing_outcome:
        overall_score, coverage, dimension_scores = result
        st.session_state.interview_report = ReportService.build(
            session,
            overall_score,
            coverage,
            dimension_scores,
            evaluations,
        )
    st.session_state.screen = "score"
    rerun()


def render():
    session = st.session_state.interview
    with st.container(key="score_panel"):
        st.markdown(
            '<div class="dashboard-eyebrow">INTERVIEW COMPLETE</div>',
            unsafe_allow_html=True,
        )
        st.title("Your score")
        score = st.session_state.score
        if score is None:
            st.metric("Score", "Unavailable")
        else:
            score_label = (
                "Score Available"
                if st.session_state.get("demo_testing_outcome")
                else "Overall score"
            )
            st.metric(score_label, f"{score:.1f}/100")

        if st.session_state.get("demo_testing_outcome"):
            st.subheader("General Testing Outcome")
            st.info(
                "A Demo marker answer was used. No report was generated; "
                "only the computed testing score is available. This is not a "
                "competency assessment."
            )
            return

        report = st.session_state.get("interview_report")
        if report is None:
            st.warning("A detailed report is unavailable because no answers were evaluated.")
            return

        summary_col, coverage_col = st.columns(2)
        with summary_col:
            st.markdown(
                '<div class="report-assessment-card">'
                '<span>Assessment</span>'
                f'<strong>{escape(coaching_label(report.overall_score or 0))}</strong>'
                "</div>",
                unsafe_allow_html=True,
            )
        with coverage_col:
            st.metric("Question coverage", report.coverage)

        st.subheader("Performance by skill")
        dimension_data = [
            {"Dimension": name.replace("_", " ").title(), "Score": value}
            for name, value in report.dimension_scores.items()
        ]
        if dimension_data:
            st.bar_chart(
                dimension_data,
                x="Dimension",
                y="Score",
                horizontal=True,
                height=280,
                width=740,
                use_container_width=False,
            )

        evaluation_map = {item.question_id: item for item in report.evaluations}
        question_data = [
            {"Question": f"Q{index + 1}", "Score": evaluation_map[question.question_id].score}
            for index, question in enumerate(session.questions)
            if question.question_id in evaluation_map
        ]
        st.subheader("Score by question")
        if question_data:
            st.bar_chart(
                question_data,
                x="Question",
                y="Score",
                height=260,
                width=740,
                use_container_width=False,
            )

        for heading, items, fallback in (
            ("Strengths", report.strengths, "No confirmed strengths from submitted answers."),
            ("Areas to improve", report.gaps, "No major gaps identified."),
            ("Recommendations", report.recommendations, "No recommendations available."),
        ):
            st.subheader(heading)
            for item in items or [fallback]:
                st.markdown(f"- {item}")

        st.subheader("Question-by-question feedback")
        for index, question in enumerate(session.questions):
            evaluation = evaluation_map.get(question.question_id)
            if evaluation is None:
                continue
            with st.expander(f"Question {index + 1} · {evaluation.score:.1f}/100"):
                st.markdown("**Question**")
                st.text(question.text)
                turn = next(
                    (item for item in session.turns if item.question_id == question.question_id),
                    None,
                )
                st.markdown("**Your answer**")
                st.text(turn.answer_text if turn and turn.answer_text else "No answer submitted.")
                st.markdown("**Dimension ratings (out of 4)**")
                st.write(
                    {
                        name.replace("_", " ").title(): rating
                        for name, rating in evaluation.dimension_ratings.items()
                    }
                )
                st.markdown("**Feedback**")
                st.write(evaluation.feedback)
                if evaluation.evidence:
                    st.markdown("**Evidence noted**")
                    for evidence in evaluation.evidence:
                        st.markdown(f"- {evidence}")
                if evaluation.improved_answer_outline:
                    st.markdown("**Suggested answer approach**")
                    st.write(evaluation.improved_answer_outline)

        pdf = ReportService.to_pdf(report, session)
        st.download_button(
            "Download detailed report (PDF)",
            data=pdf,
            file_name="ai_interview_report.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=False,
        )
        st.caption("AI-generated coaching guidance for practice—not a hiring decision.")

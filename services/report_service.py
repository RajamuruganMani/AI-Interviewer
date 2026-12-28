from html import escape
from io import BytesIO
from pathlib import Path
from typing import Iterable

import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from models.schemas import InterviewReport, QuestionEvaluation


COACHING_BANDS = (
    (85, "Strong performance"),
    (70, "Good performance; targeted improvement"),
    (50, "Developing; additional practice recommended"),
    (0, "Significant practice recommended"),
)

FONT_DIR = Path(reportlab.__file__).resolve().parent / "fonts"
pdfmetrics.registerFont(TTFont("InterviewReport", str(FONT_DIR / "Vera.ttf")))
pdfmetrics.registerFont(TTFont("InterviewReport-Bold", str(FONT_DIR / "VeraBd.ttf")))
pdfmetrics.registerFont(TTFont("InterviewReport-Italic", str(FONT_DIR / "VeraIt.ttf")))
pdfmetrics.registerFont(TTFont("InterviewReport-BoldItalic", str(FONT_DIR / "VeraBI.ttf")))
pdfmetrics.registerFontFamily(
    "InterviewReport",
    normal="InterviewReport",
    bold="InterviewReport-Bold",
    italic="InterviewReport-Italic",
    boldItalic="InterviewReport-BoldItalic",
)


def coaching_label(score: float) -> str:
    for minimum, label in COACHING_BANDS:
        if score >= minimum:
            return label
    return "Significant practice recommended"


class ReportService:
    @staticmethod
    def is_demo_testing_outcome(
        session,
        *,
        demo_access: bool,
        authenticated: bool,
    ) -> bool:
        return (
            demo_access
            and not authenticated
            and any(turn.answer_text == "demo" for turn in session.turns)
        )

    @staticmethod
    def build(session, overall_score, coverage, dimension_scores,
              evaluations: Iterable[QuestionEvaluation]) -> InterviewReport:
        evaluations = list(evaluations)
        strengths = []
        gaps = []
        recommendations = []

        for item in evaluations:
            if item.score >= 70:
                strengths.append(item.feedback)
            elif item.score < 50:
                gaps.append(item.feedback)
            if item.improved_answer_outline:
                recommendations.append(item.improved_answer_outline)

        if not recommendations:
            recommendations = [
                "Use a clear opening, reasoning, and concrete example in every answer.",
                "Practice role-specific trade-offs and explain your decision process.",
                "Prepare concise evidence for projects and prior experience.",
            ]
        recommendations = list(dict.fromkeys(recommendations))[:5]

        coverage_count = int(coverage.split("/", 1)[0])
        coverage_total = int(coverage.split("/", 1)[1])
        status = "complete" if coverage_count >= coverage_total else "partial"

        return InterviewReport(
            session_id=session.session_id,
            completion_status=status,
            coverage=coverage,
            overall_score=overall_score,
            dimension_scores=dimension_scores,
            evaluations=evaluations,
            strengths=strengths[:5],
            gaps=gaps[:5],
            recommendations=recommendations,
        )

    @staticmethod
    def to_pdf(report: InterviewReport, session) -> bytes:
        buffer = BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm,
            title="AI Mock Interview Report",
            author="AI Interviewer",
        )
        styles = getSampleStyleSheet()
        styles["Normal"].fontName = "InterviewReport"
        styles["BodyText"].fontName = "InterviewReport"
        styles["Title"].fontName = "InterviewReport-Bold"
        styles["Heading2"].fontName = "InterviewReport-Bold"
        styles["Heading3"].fontName = "InterviewReport-Bold"
        styles.add(
            ParagraphStyle(
                name="ReportSubtitle",
                parent=styles["Normal"],
                fontName="InterviewReport",
                textColor=colors.HexColor("#475569"),
                spaceAfter=12,
            )
        )
        styles.add(
            ParagraphStyle(
                name="ReportSection",
                parent=styles["Heading2"],
                fontName="InterviewReport-Bold",
                textColor=colors.HexColor("#1D4ED8"),
                spaceBefore=12,
                spaceAfter=6,
            )
        )
        styles.add(
            ParagraphStyle(
                name="ReportBody",
                parent=styles["BodyText"],
                fontName="InterviewReport",
                leading=14,
                spaceAfter=5,
            )
        )
        styles.add(
            ParagraphStyle(
                name="ReportQuestion",
                parent=styles["Heading3"],
                fontName="InterviewReport-Bold",
                textColor=colors.HexColor("#0F172A"),
                spaceBefore=10,
                spaceAfter=5,
            )
        )

        story = [
            Paragraph("AI Mock Interview Report", styles["Title"]),
            Paragraph(
                f"{escape(session.profile.name)} · {escape(session.profile.target_role)}",
                styles["ReportSubtitle"],
            ),
        ]
        summary_rows = [
            ["Overall score", f"{report.overall_score:.1f}/100" if report.overall_score is not None else "Unavailable"],
            ["Completion", report.completion_status.title()],
            ["Question coverage", report.coverage],
            ["Assessment", coaching_label(report.overall_score or 0)],
        ]
        summary = Table(summary_rows, colWidths=[45 * mm, 115 * mm])
        summary.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EFF6FF")),
                    ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1E3A8A")),
                    ("FONTNAME", (0, 0), (0, -1), "InterviewReport-Bold"),
                    ("FONTNAME", (1, 0), (1, -1), "InterviewReport"),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DBEAFE")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )
        story.extend([summary, Paragraph("Dimension breakdown", styles["ReportSection"])])
        story.append(
            _HorizontalBarChart(
                [(name.replace("_", " ").title(), value) for name, value in report.dimension_scores.items()]
            )
        )

        evaluation_map = {item.question_id: item for item in report.evaluations}
        if report.evaluations:
            story.extend(
                [
                    Paragraph("Question scores", styles["ReportSection"]),
                    _HorizontalBarChart(
                        [
                            (f"Q{index + 1}", evaluation_map[question.question_id].score)
                            for index, question in enumerate(session.questions)
                            if question.question_id in evaluation_map
                        ],
                        label_width=18 * mm,
                    ),
                ]
            )

        for heading, items, empty in (
            ("Strengths", report.strengths, "No confirmed strengths from submitted answers."),
            ("Areas to improve", report.gaps, "No major gaps identified."),
            ("Recommendations", report.recommendations, ""),
        ):
            story.append(Paragraph(heading, styles["ReportSection"]))
            for item in items or ([empty] if empty else []):
                story.append(Paragraph(f"• {escape(item)}", styles["ReportBody"]))

        story.append(Paragraph("Question-by-question feedback", styles["ReportSection"]))
        turn_map = {turn.question_id: turn for turn in session.turns}
        for index, question in enumerate(session.questions):
            evaluation = evaluation_map.get(question.question_id)
            if evaluation is None:
                continue
            story.append(
                Paragraph(
                    f"Question {index + 1} · {evaluation.score:.1f}/100",
                    styles["ReportQuestion"],
                )
            )
            story.append(Paragraph(escape(question.text), styles["ReportBody"]))
            turn = turn_map.get(question.question_id)
            answer = turn.answer_text if turn else ""
            story.append(
                Paragraph(
                    f"<b>Answer:</b> {escape(answer) if answer else 'No answer submitted.'}",
                    styles["ReportBody"],
                )
            )
            ratings = ", ".join(
                f"{escape(name.replace('_', ' ').title())}: {rating}/4"
                for name, rating in evaluation.dimension_ratings.items()
            )
            if ratings:
                story.append(Paragraph(f"<b>Ratings:</b> {ratings}", styles["ReportBody"]))
            story.append(
                Paragraph(
                    f"<b>Feedback:</b> {escape(evaluation.feedback)}",
                    styles["ReportBody"],
                )
            )
            if evaluation.evidence:
                evidence = "; ".join(escape(item) for item in evaluation.evidence)
                story.append(Paragraph(f"<b>Evidence:</b> {evidence}", styles["ReportBody"]))
            if evaluation.improved_answer_outline:
                story.append(
                    Paragraph(
                        f"<b>Suggested answer approach:</b> "
                        f"{escape(evaluation.improved_answer_outline)}",
                        styles["ReportBody"],
                    )
                )

        story.append(
            Spacer(1, 8)
        )
        story.append(
            Paragraph(
                "Coaching scores are AI-generated estimates for practice, not hiring decisions.",
                styles["ReportSubtitle"],
            )
        )
        document.build(story, onFirstPage=_draw_page_number, onLaterPages=_draw_page_number)
        return buffer.getvalue()

    @staticmethod
    def to_markdown(report: InterviewReport, candidate_name: str = "") -> str:
        score = "No score - unresolved answers" if report.overall_score is None else f"{report.overall_score:.1f}/100"
        lines = [
            "# AI Mock Interview Report",
            f"\n**Candidate:** {candidate_name or 'Candidate'}",
            f"**Status:** {report.completion_status.title()}",
            f"**Coverage:** {report.coverage}",
            f"**Overall score:** {score}",
            "",
            "## Dimension breakdown",
        ]
        for name, value in report.dimension_scores.items():
            lines.append(f"- **{name.title()}:** {value:.1f}/100")

        lines.extend(["", "## Strengths"])
        lines.extend([f"- {item}" for item in report.strengths] or ["- No confirmed strengths from submitted answers."])
        lines.extend(["", "## Gaps"])
        lines.extend([f"- {item}" for item in report.gaps] or ["- No major gaps identified."])
        lines.extend(["", "## Improvement plan"])
        lines.extend([f"- {item}" for item in report.recommendations])
        lines.extend(["", "## Question feedback"])
        for item in report.evaluations:
            lines.append(f"\n### {item.question_id} - {item.score:.1f}/100")
            lines.append(f"- {item.feedback}")
            if item.evidence:
                lines.append("- Evidence: " + "; ".join(item.evidence))
            if item.improved_answer_outline:
                lines.append("- Improved answer outline: " + item.improved_answer_outline)
        lines.append("\n> Coaching scores are estimates, not hiring decisions.")
        return "\n".join(lines)


class _HorizontalBarChart(Flowable):
    def __init__(self, values, label_width=42 * mm):
        super().__init__()
        self.values = values
        self.label_width = label_width
        self.row_height = 8 * mm
        self.height = max(self.row_height, len(values) * self.row_height)

    def wrap(self, available_width, available_height):
        self.width = available_width
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        bar_width = max(20 * mm, self.width - self.label_width - 20 * mm)
        for index, (label, raw_value) in enumerate(self.values):
            value = max(0, min(100, float(raw_value)))
            y = self.height - (index + 1) * self.row_height + 2 * mm
            canvas.setFont("InterviewReport", 8)
            canvas.setFillColor(colors.HexColor("#334155"))
            canvas.drawString(0, y + 1.5 * mm, label[:24])
            canvas.setFillColor(colors.HexColor("#E2E8F0"))
            canvas.roundRect(self.label_width, y, bar_width, 4 * mm, 2 * mm, fill=1, stroke=0)
            canvas.setFillColor(colors.HexColor("#2563EB"))
            canvas.roundRect(
                self.label_width,
                y,
                bar_width * value / 100,
                4 * mm,
                2 * mm,
                fill=1,
                stroke=0,
            )
            canvas.setFillColor(colors.HexColor("#0F172A"))
            canvas.drawRightString(self.width, y + 1.5 * mm, f"{value:.1f}")


def _draw_page_number(canvas, document):
    canvas.saveState()
    canvas.setFont("InterviewReport", 8)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawCentredString(A4[0] / 2, 10 * mm, f"Page {document.page}")
    canvas.restoreState()

from typing import Dict, Iterable, Optional

from models.schemas import InterviewSession, QuestionEvaluation


DIMENSION_WEIGHTS = {
    "correctness": 0.35,
    "relevance": 0.25,
    "depth": 0.20,
    "clarity": 0.15,
    "examples": 0.05,
}
DIMENSION_ALIASES = {
    "correctness": "correctness",
    "competency": "correctness",
    "relevance": "relevance",
    "depth": "depth",
    "reasoning": "depth",
    "clarity": "clarity",
    "supporting_examples": "examples",
    "examples": "examples",
}


def question_score(ratings: Dict[str, int]) -> float:
    total = 0.0
    for key, weight in DIMENSION_WEIGHTS.items():
        rating = ratings.get(key)
        if rating is None:
            aliases = [alias for alias, target in DIMENSION_ALIASES.items() if target == key]
            rating = next((ratings.get(alias) for alias in aliases if ratings.get(alias) is not None), 0)
        rating = max(0, min(4, int(rating)))
        total += weight * rating / 4
    return round(total * 100, 1)


class EvaluationService:
    @staticmethod
    def demo_answer_payload(
        answer: str,
        *,
        demo_access: bool,
        authenticated: bool,
    ) -> Optional[dict]:
        if not demo_access or authenticated or answer != "demo":
            return None

        return {
            "dimension_ratings": {key: 4 for key in DIMENSION_WEIGHTS},
            "evidence": ["Exact demo marker response accepted for demonstration."],
            "feedback": (
                "Full credit was granted for the Demo-mode demonstration marker; "
                "this is not an assessment of interview competency."
            ),
            "improved_answer_outline": (
                "For a genuine assessment, answer the question with relevant reasoning "
                "and a concrete example."
            ),
        }

    @staticmethod
    def validate_ratings(payload: dict) -> Dict[str, int]:
        raw = payload.get("dimension_ratings", payload)
        ratings = {}
        for key, value in raw.items():
            if key in DIMENSION_ALIASES:
                canonical = DIMENSION_ALIASES[key]
                ratings[canonical] = max(0, min(4, int(value)))
        for key in DIMENSION_WEIGHTS:
            ratings.setdefault(key, 0)
        return ratings

    @staticmethod
    def evaluate_payload(question_id: str, payload: dict) -> QuestionEvaluation:
        ratings = EvaluationService.validate_ratings(payload)
        evidence = payload.get("evidence", [])
        if not isinstance(evidence, list):
            evidence = []
        evaluation = QuestionEvaluation(
            question_id=question_id,
            dimension_ratings=ratings,
            evidence=[str(item) for item in evidence],
            feedback=str(payload.get("feedback", "Insufficient evidence to provide detailed feedback.")),
            improved_answer_outline=str(payload.get("improved_answer_outline", "")),
        )
        evaluation.score = question_score(ratings)
        return evaluation

    @staticmethod
    def aggregate(session: InterviewSession, evaluations: Iterable[QuestionEvaluation]):
        evaluations = list(evaluations)
        evaluated_ids = {item.question_id for item in evaluations}
        turn_map = {turn.question_id: turn for turn in session.turns}

        if not evaluations:
            return None

        if session.state == "Evaluating":
            complete = len(turn_map) >= len(session.questions)
        else:
            complete = session.current_index >= len(session.questions) and len(turn_map) >= len(session.questions)

        coverage_count = sum(
            1 for turn in session.turns
            if turn.status in {"answered", "committed", "skipped"} or turn.answer_text
        )
        coverage = f"{coverage_count}/{len(session.questions)}"

        if complete:
            all_scores = []
            for question in session.questions:
                if question.question_id in evaluated_ids:
                    all_scores.append(next(item.score for item in evaluations if item.question_id == question.question_id))
                else:
                    all_scores.append(0.0)
            overall = round(sum(all_scores) / len(session.questions), 1) if session.questions else 0.0
        else:
            submitted_scores = [item.score for item in evaluations]
            overall = round(sum(submitted_scores) / len(submitted_scores), 1) if submitted_scores else None

        dimension_totals = {key: [] for key in DIMENSION_WEIGHTS}
        for evaluation in evaluations:
            for key in DIMENSION_WEIGHTS:
                dimension_totals[key].append(evaluation.dimension_ratings.get(key, 0))
        dimension_scores = {
            key: round(sum(values) / (len(values) * 4) * 100, 1) if values else 0.0
            for key, values in dimension_totals.items()
        }
        return overall, coverage, dimension_scores

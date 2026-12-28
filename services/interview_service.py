from datetime import datetime
from typing import Optional

from models.schemas import InterviewSession, Turn
from utils.session import new_turn_id


class InterviewService:
    @staticmethod
    def committed_turn(session: InterviewSession, question_id: str) -> Optional[Turn]:
        for turn in session.turns:
            if turn.question_id == question_id and turn.status in {"answered", "committed"}:
                return turn
        return None

    @staticmethod
    def commit_answer(session: InterviewSession, question_id: str, answer: str,
                      clarification_question: str = "", clarification_answer: str = "",
                      turn_id: Optional[str] = None, skipped: bool = False) -> Turn:
        existing = InterviewService.committed_turn(session, question_id)
        if existing:
            return existing
        turn = Turn(
            turn_id=turn_id or new_turn_id(question_id),
            question_id=question_id,
            answer_text="" if skipped else answer.strip(),
            clarification_question=clarification_question,
            clarification_answer=clarification_answer,
            status="skipped" if skipped else "committed",
            timestamp=datetime.utcnow(),
        )
        session.turns.append(turn)
        if session.current_index < len(session.questions) - 1:
            session.current_index += 1
        else:
            session.current_index = len(session.questions)
        return turn

    @staticmethod
    def advance(session: InterviewSession, skipped: bool = False) -> None:
        if session.current_index < len(session.questions):
            session.current_index += 1

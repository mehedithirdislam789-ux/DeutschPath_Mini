
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Vocabulary, QuizAttempt
from app.schemas import ProgressResponse

router = APIRouter(prefix="/api/progress", tags=["Progress"])


@router.get("", response_model=ProgressResponse)
def get_progress(db: Session = Depends(get_db)):
    total_words = db.scalar(
        select(func.count(Vocabulary.id))
    ) or 0

    total_attempts = db.scalar(
        select(func.count(QuizAttempt.id))
    ) or 0

    correct_answers = db.scalar(
        select(func.count(QuizAttempt.id)).where(
            QuizAttempt.is_correct.is_(True)
        )
    ) or 0

    incorrect_answers = total_attempts - correct_answers

    words_practised = db.scalar(
        select(func.count(func.distinct(QuizAttempt.vocabulary_id)))
    ) or 0

    accuracy_percentage = (
        round((correct_answers / total_attempts) * 100, 2)
        if total_attempts > 0
        else 0.0
    )

    return ProgressResponse(
        total_words=total_words,
        total_attempts=total_attempts,
        correct_answers=correct_answers,
        incorrect_answers=incorrect_answers,
        accuracy_percentage=accuracy_percentage,
        words_practised=words_practised,
    )


import random
import secrets
import threading
import time

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Vocabulary, QuizAttempt
from app.schemas import (
    QuizQuestion,
    QuizAnswer,
    QuizResult,
)


router = APIRouter(
    prefix="/api/quiz",
    tags=["Quiz"],
)


# Pending questions are temporary.
# Completed attempts are saved permanently in SQLite.
QUESTION_LIFETIME = 15 * 60
MAX_PENDING_QUESTIONS = 1000

pending_questions = {}
pending_lock = threading.Lock()


def clean_expired_questions():
    """Remove questions older than 15 minutes."""
    now = time.monotonic()

    expired_ids = [
        question_id
        for question_id, question in pending_questions.items()
        if now - question["created_at"] > QUESTION_LIFETIME
    ]

    for question_id in expired_ids:
        pending_questions.pop(question_id, None)


@router.get(
    "/question",
    response_model=QuizQuestion,
)
def generate_question(
    db: Session = Depends(get_db),
):
    # Load saved vocabulary
    words = db.scalars(
        select(Vocabulary)
    ).all()

    # Group by unique English meaning
    unique_meanings = {}

    for word in words:
        key = word.english_meaning.strip().casefold()

        if key not in unique_meanings:
            unique_meanings[key] = word.english_meaning

    if len(unique_meanings) < 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "At least four vocabulary entries "
                "with different English meanings are required."
            ),
        )

    # Choose a random German vocabulary entry
    selected_word = random.choice(words)

    correct_answer = selected_word.english_meaning

    # Find three different incorrect meanings
    incorrect_answers = [
        meaning
        for key, meaning in unique_meanings.items()
        if key != correct_answer.strip().casefold()
    ]

    incorrect_answers = random.sample(
        incorrect_answers,
        3,
    )

    # Create four randomized options
    options = incorrect_answers + [correct_answer]
    random.shuffle(options)

    # Create a secure random question identifier
    question_id = secrets.token_urlsafe(24)

    with pending_lock:
        clean_expired_questions()

        if len(pending_questions) >= MAX_PENDING_QUESTIONS:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Too many pending questions. Try again later.",
            )

        pending_questions[question_id] = {
            "vocabulary_id": selected_word.id,
            "correct_answer": correct_answer,
            "options": options,
            "created_at": time.monotonic(),
        }

    return QuizQuestion(
        question_id=question_id,
        vocabulary_id=selected_word.id,
        german_word=selected_word.german_word,
        options=options,
    )


@router.post(
    "/answer",
    response_model=QuizResult,
)
def check_answer(
    answer: QuizAnswer,
    db: Session = Depends(get_db),
):
    # Protect question state from concurrent requests
    with pending_lock:
        clean_expired_questions()

        question = pending_questions.get(
            answer.question_id
        )

        if question is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=(
                    "Question not found, expired, "
                    "or already answered."
                ),
            )

        if answer.selected_answer not in question["options"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected answer is not a valid option.",
            )

        correct_answer = question["correct_answer"]

        is_correct = (
            answer.selected_answer == correct_answer
        )

        # Record the attempt in SQLite
        attempt = QuizAttempt(
            vocabulary_id=question["vocabulary_id"],
            selected_answer=answer.selected_answer,
            is_correct=is_correct,
        )

        try:
            db.add(attempt)
            db.commit()

        except Exception:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to save quiz attempt.",
            )

        # Remove only after the attempt was saved
        pending_questions.pop(answer.question_id, None)

    return QuizResult(
        is_correct=is_correct,
        correct_answer=correct_answer,
    )

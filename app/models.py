
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Vocabulary(Base):
    __tablename__ = "vocabulary"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    german_word: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    english_meaning: Mapped[str] = mapped_column(
        String(250),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    quiz_attempts: Mapped[list["QuizAttempt"]] = relationship(
        back_populates="vocabulary",
    )


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    vocabulary_id: Mapped[int] = mapped_column(
        ForeignKey("vocabulary.id"),
        nullable=False,
    )

    selected_answer: Mapped[str] = mapped_column(
        String(250),
        nullable=False,
    )

    is_correct: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    attempted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    vocabulary: Mapped["Vocabulary"] = relationship(
        back_populates="quiz_attempts",
    )

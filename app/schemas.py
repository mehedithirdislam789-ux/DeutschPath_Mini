
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class VocabularyCreate(BaseModel):
    german_word: str = Field(
        min_length=1,
        max_length=150,
    )

    english_meaning: str = Field(
        min_length=1,
        max_length=250,
    )

    @field_validator(
        "german_word",
        "english_meaning",
    )
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value


class VocabularyResponse(BaseModel):
    id: int
    german_word: str
    english_meaning: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuizQuestion(BaseModel):
    question_id: str
    vocabulary_id: int
    german_word: str
    options: list[str]


class QuizAnswer(BaseModel):
    question_id: str = Field(
        min_length=1,
        max_length=150,
    )

    selected_answer: str = Field(
        min_length=1,
        max_length=250,
    )

    @field_validator(
        "question_id",
        "selected_answer",
    )
    @classmethod
    def validate_answer(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value


class QuizResult(BaseModel):
    is_correct: bool
    correct_answer: str


class ProgressResponse(BaseModel):
    total_words: int
    total_attempts: int
    correct_answers: int
    incorrect_answers: int
    accuracy_percentage: float
    words_practised: int

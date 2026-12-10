
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Vocabulary
from app.schemas import VocabularyCreate, VocabularyResponse


router = APIRouter(
    prefix="/api/vocabulary",
    tags=["Vocabulary"],
)


# Retrieve all saved vocabulary
@router.get(
    "",
    response_model=list[VocabularyResponse],
)
def get_vocabulary(
    db: Session = Depends(get_db),
):
    statement = select(Vocabulary).order_by(
        Vocabulary.created_at.desc(),
        Vocabulary.id.desc(),
    )

    vocabulary = db.scalars(statement).all()

    return vocabulary


# Retrieve one vocabulary entry
@router.get(
    "/{vocabulary_id}",
    response_model=VocabularyResponse,
)
def get_vocabulary_by_id(
    vocabulary_id: int,
    db: Session = Depends(get_db),
):
    vocabulary = db.get(
        Vocabulary,
        vocabulary_id,
    )

    if vocabulary is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vocabulary entry not found.",
        )

    return vocabulary


# Add a new vocabulary entry
@router.post(
    "",
    response_model=VocabularyResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_vocabulary(
    data: VocabularyCreate,
    db: Session = Depends(get_db),
):
    # Check for duplicate German-English pairs
    existing_entries = db.scalars(
        select(Vocabulary).where(
            Vocabulary.german_word == data.german_word
        )
    ).all()

    for entry in existing_entries:
        same_german = (
            entry.german_word.casefold()
            == data.german_word.casefold()
        )

        same_english = (
            entry.english_meaning.casefold()
            == data.english_meaning.casefold()
        )

        if same_german and same_english:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This vocabulary entry already exists.",
            )

    new_vocabulary = Vocabulary(
        german_word=data.german_word,
        english_meaning=data.english_meaning,
    )

    try:
        db.add(new_vocabulary)
        db.commit()
        db.refresh(new_vocabulary)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save vocabulary.",
        )

    return new_vocabulary

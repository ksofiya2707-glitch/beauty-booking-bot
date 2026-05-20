from database.db import SessionLocal
from database.models import User


def set_user_language(telegram_id: int, language: str):
    db = SessionLocal()

    user = db.query(User).filter(
        User.telegram_id == telegram_id
    ).first()

    if not user:
        user = User(
            telegram_id=telegram_id,
            language=language
        )
        db.add(user)
    else:
        user.language = language

    db.commit()
    db.close()


def get_user_language(telegram_id: int):
    db = SessionLocal()

    user = db.query(User).filter(
        User.telegram_id == telegram_id
    ).first()

    lang = user.language if user else "ru"

    db.close()

    return lang
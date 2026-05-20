from database.db import SessionLocal
from database.models import ClosedDay


def close_day(date, reason=None):
    db = SessionLocal()

    existing = db.query(ClosedDay).filter(
        ClosedDay.date == date
    ).first()

    if not existing:
        closed_day = ClosedDay(
            date=date,
            reason=reason
        )
        db.add(closed_day)

    db.commit()
    db.close()


def open_day(date):
    db = SessionLocal()

    closed_day = db.query(ClosedDay).filter(
        ClosedDay.date == date
    ).first()

    if closed_day:
        db.delete(closed_day)

    db.commit()
    db.close()


def is_closed_day(date):
    db = SessionLocal()

    closed_day = db.query(ClosedDay).filter(
        ClosedDay.date == date
    ).first()

    db.close()

    return closed_day is not None

def get_closed_days():
    db = SessionLocal()

    days = db.query(ClosedDay).order_by(ClosedDay.date).all()

    result = [d.date for d in days]

    db.close()

    return result
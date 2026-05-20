from datetime import date

from database.db import SessionLocal
from database.models import MasterSettings


def get_booking_open_until():
    db = SessionLocal()

    settings = db.query(MasterSettings).first()

    if not settings:
        settings = MasterSettings(
            booking_open_until=date.today()
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)

    result = settings.booking_open_until

    db.close()

    return result


def set_booking_open_until(target_date):
    db = SessionLocal()

    settings = db.query(MasterSettings).first()

    if not settings:
        settings = MasterSettings(
            booking_open_until=target_date
        )
        db.add(settings)
    else:
        settings.booking_open_until = target_date

    db.commit()
    db.close()

def get_booking_status_text():
    open_until = get_booking_open_until()

    if not open_until:
        return "Запись закрыта"

    return f"📌 Запись открыта до: {open_until.strftime('%d.%m.%Y')}"
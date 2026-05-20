from datetime import timedelta

from sqlalchemy import select
from database.db import SessionLocal
from database.models import Booking

BUFFER_MINUTES = 10

def is_slot_taken(dt):

    db = SessionLocal()

    exists = db.query(Booking).filter(
        Booking.datetime == dt,
        Booking.status != "cancelled"
    ).first()

    db.close()

    return exists is not None

def is_overlap(start1, end1, start2, end2):
    return not (end1 <= start2 or start1 >= end2)


def get_available_slots(slots, duration):

    db = SessionLocal()

    bookings = db.query(Booking).filter(
        Booking.status != "cancelled"
    ).all()

    available = []

    for slot in slots:

        # конец нового слота (с буфером)
        slot_end = slot + timedelta(
            minutes=duration + BUFFER_MINUTES
        )

        conflict = False

        for booking in bookings:

            booking_end = booking.datetime + timedelta(
                minutes=(booking.duration or 60) + BUFFER_MINUTES
            )

            if is_overlap(
                slot,
                slot_end,
                booking.datetime,
                booking_end
            ):
                conflict = True
                break

        if not conflict:
            available.append(slot)

    db.close()

    return available
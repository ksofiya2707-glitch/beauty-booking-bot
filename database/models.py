from database.db import Base
from sqlalchemy import UniqueConstraint
from sqlalchemy import Column, Integer, String, Date, DateTime


class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        UniqueConstraint("datetime", name="unique_booking_datetime"),
    )

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer)

    client_name = Column(String)
    phone = Column(String)

    service = Column(String)

    datetime = Column(DateTime)
    duration = Column(Integer)

    status = Column(String)

    username = Column(String)
    created_at = Column(DateTime)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True)
    language = Column(String, default="ru")

class MasterSettings(Base):
    __tablename__ = "master_settings"

    id = Column(Integer, primary_key=True)
    booking_open_until = Column(Date, nullable=True)


class ClosedDay(Base):
    __tablename__ = "closed_days"

    id = Column(Integer, primary_key=True)
    date = Column(Date, unique=True, nullable=False)
    reason = Column(String, nullable=True)
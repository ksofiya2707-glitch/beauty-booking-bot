import asyncio
from datetime import datetime, timedelta
from database.db import SessionLocal
from database.models import Booking

from services.user_service import get_user_language
from services.lang import t

async def reminder_loop(bot):

    while True:

        db = SessionLocal()

        bookings = db.query(Booking).filter(
            Booking.status == "confirmed"
        ).all()

        now = datetime.now()

        for b in bookings:
            lang = get_user_language(b.user_id)

            diff = b.datetime - now

            if timedelta(hours=23, minutes=59) > diff > timedelta(hours=23):
                await bot.send_message(
                    b.user_id,
                    t(lang, "reminder_tomorrow")
                )

            if timedelta(hours=2, minutes=1) > diff > timedelta(hours=2):
                await bot.send_message(
                    b.user_id,
                    t(lang, "reminder_2_hours")
                )

        db.close()

        await asyncio.sleep(60)
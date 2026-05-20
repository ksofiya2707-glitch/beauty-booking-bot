import asyncio
import logging

from aiogram import Bot

from config import TOKEN
from bot.dp import dp

from services.reminders import reminder_loop
from handlers.client import router as client_router
from handlers.calendar import router as calendar_router
from handlers.admin import router as admin_router

from database.db import Base, engine
from database import models


async def main():
    logging.basicConfig(level=logging.INFO)

    Base.metadata.create_all(bind=engine)

    bot = Bot(token=TOKEN)

    dp.include_router(client_router)
    dp.include_router(calendar_router)
    dp.include_router(admin_router)

    asyncio.create_task(reminder_loop(bot))

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
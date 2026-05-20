from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from config import MASTER_ID
from services.lang import t


def get_main_menu(user_id: int, lang: str = "ru"):

    if user_id == int(MASTER_ID):
        return ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🆕 Новые записи")],
                [KeyboardButton(text="🗓 Расписание")],
                [KeyboardButton(text="📊 Excel отчёт")],
                [KeyboardButton(text="🚨 Форс-отмена")],
                [KeyboardButton(text="⚙️ Настройки записи")],
            ],
            resize_keyboard=True,
            input_field_placeholder="Панель мастера"
        )

    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "book"))],
            [KeyboardButton(text=t(lang, "my_bookings"))],
            [KeyboardButton(text=t(lang, "cancel_booking"))],
            [KeyboardButton(text=t(lang, "reschedule"))],
            [KeyboardButton(text=t(lang, "change_language"))],
        ],
        resize_keyboard=True,
        input_field_placeholder=t(lang, "choose_action")
    )
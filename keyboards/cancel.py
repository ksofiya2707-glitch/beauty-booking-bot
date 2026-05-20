from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from services.lang import t


def cancel_keyboard(lang: str):
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "cancel_action"))]
        ],
        resize_keyboard=True
    )
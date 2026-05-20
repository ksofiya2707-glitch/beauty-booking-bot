from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def admin_settings_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📅 Открыть запись до даты")],
            [KeyboardButton(text="🚫 Закрыть день")],
            [KeyboardButton(text="✅ Открыть закрытый день")],
            [KeyboardButton(text="📋 Закрытые дни")],
            [KeyboardButton(text="⬅️ Назад")],
        ],
        resize_keyboard=True
    )
from datetime import datetime, timedelta
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def admin_days_keyboard(days=7):
    keyboard = []

    # быстрые кнопки
    keyboard.append([
        InlineKeyboardButton(
            text="📍 Сегодня",
            callback_data="admin_quick|today"
        ),
        InlineKeyboardButton(
            text="⏭ Завтра",
            callback_data="admin_quick|tomorrow"
        ),
    ])

    keyboard.append([
        InlineKeyboardButton(
            text="📅 Неделя",
            callback_data="admin_quick|week"
        )
    ])

    today = datetime.now()
    row = []

    for i in range(days):
        day = today + timedelta(days=i)

        row.append(
            InlineKeyboardButton(
                text=day.strftime("%d.%m"),
                callback_data=f"admin_day|{day.strftime('%Y-%m-%d')}"
            )
        )

        if len(row) == 3:
            keyboard.append(row)
            row = []

    if row:
        keyboard.append(row)

    return InlineKeyboardMarkup(inline_keyboard=keyboard)
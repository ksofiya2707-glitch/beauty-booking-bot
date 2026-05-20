from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def slots_keyboard(slots):
    keyboard = []

    for dt in slots:
        text = dt.strftime("%d.%m %H:%M")
        callback = dt.strftime("%Y-%m-%d %H:%M")

        keyboard.append([
            InlineKeyboardButton(
                text=text,
                callback_data=f"slot|{callback}"
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)
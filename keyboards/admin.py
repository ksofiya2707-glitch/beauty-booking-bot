from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


admin_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🆕 Новые записи")],
        [KeyboardButton(text="🗓 Расписание")],
        [KeyboardButton(text="📊 Excel отчёт")],
        [KeyboardButton(text="🚨 Форс-отмена")],
        [KeyboardButton(text="⚙️ Настройки записи")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Панель мастера"
)


def booking_actions(booking_id: int):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Принять",
                    callback_data=f"confirm|{booking_id}"
                ),
                InlineKeyboardButton(
                    text="❌ Отклонить",
                    callback_data=f"cancel|{booking_id}"
                )
            ]
        ]
    )
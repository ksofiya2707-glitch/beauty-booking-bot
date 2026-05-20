from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from services.lang import t
from services.services import SERVICES, get_service_price, get_service_duration

def services_keyboard(lang: str):
    keyboard = []

    for service_id, service in SERVICES.items():
        keyboard.append([
            InlineKeyboardButton(
                text=(
                    f"{t(lang, service['title_key'])} • "
                    f"{get_service_duration(service_id)} min • "
                    f"{get_service_price(service_id)}€"
                ),
                callback_data=f"service|{service_id}"
            )
        ])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)
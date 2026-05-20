from datetime import date
import calendar

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from services.closed_days import is_closed_day
from services.master_settings import get_booking_open_until


MONTHS_RU = {
    1: "Январь", 2: "Февраль", 3: "Март",
    4: "Апрель", 5: "Май", 6: "Июнь",
    7: "Июль", 8: "Август", 9: "Сентябрь",
    10: "Октябрь", 11: "Ноябрь", 12: "Декабрь",
}


def custom_calendar(year: int, month: int, mode: str = "booking"):
    today = date.today()
    open_until = get_booking_open_until()

    keyboard = []

    keyboard.append([
        InlineKeyboardButton(
            text=f"{MONTHS_RU[month]} {year}",
            callback_data="ignore"
        )
    ])

    keyboard.append([
        InlineKeyboardButton(text="◀️", callback_data=f"cal_prev|{year}|{month}|{mode}"),
        InlineKeyboardButton(text="▶️", callback_data=f"cal_next|{year}|{month}|{mode}")
    ])

    keyboard.append([
        InlineKeyboardButton(text="Пн", callback_data="ignore"),
        InlineKeyboardButton(text="Вт", callback_data="ignore"),
        InlineKeyboardButton(text="Ср", callback_data="ignore"),
        InlineKeyboardButton(text="Чт", callback_data="ignore"),
        InlineKeyboardButton(text="Пт", callback_data="ignore"),
        InlineKeyboardButton(text="Сб", callback_data="ignore"),
        InlineKeyboardButton(text="Вс", callback_data="ignore"),
    ])

    for week in calendar.monthcalendar(year, month):
        row = []

        for day in week:
            if day == 0:
                row.append(InlineKeyboardButton(text=" ", callback_data="ignore"))
                continue

            current_date = date(year, month, day)
            closed = is_closed_day(current_date)

            callback = f"custom_date|{current_date.strftime('%Y-%m-%d')}"

            # прошедшие даты
            if current_date < today:
                row.append(InlineKeyboardButton(text=" ", callback_data="ignore"))
                continue

            # режим: открыть запись до даты
            if mode == "open_until":
                text = f"•{day}" if current_date == today else str(day)
                row.append(InlineKeyboardButton(text=text, callback_data=callback))
                continue

            # режим: закрыть день
            if mode == "close_day":
                if closed:
                    row.append(InlineKeyboardButton(text="🚫", callback_data="ignore"))
                else:
                    text = f"•{day}" if current_date == today else str(day)
                    row.append(InlineKeyboardButton(text=text, callback_data=callback))
                continue

            # режим: открыть закрытый день
            if mode == "open_closed_day":
                if closed:
                    row.append(InlineKeyboardButton(text="🚫", callback_data=callback))
                else:
                    row.append(InlineKeyboardButton(text=" ", callback_data="ignore"))
                continue

            # обычная запись клиента
            if closed:
                row.append(InlineKeyboardButton(text="🚫", callback_data="ignore"))
            elif current_date > open_until:
                row.append(InlineKeyboardButton(text="🔒", callback_data="ignore"))
            else:
                text = f"•{day}" if current_date == today else str(day)
                row.append(InlineKeyboardButton(text=text, callback_data=callback))

        keyboard.append(row)

    return InlineKeyboardMarkup(inline_keyboard=keyboard)
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from states.booking import BookingState

from datetime import datetime, timedelta, date
from services.custom_calendar import custom_calendar
from services.master_settings import get_booking_status_text
from services.closed_days import get_closed_days

from database.db import SessionLocal
from database.models import Booking
from config import MASTER_ID
from services.excel_export import export_bookings
from keyboards.admin import booking_actions
from keyboards.admin_settings import admin_settings_keyboard
from keyboards.menu import get_main_menu

from services.user_service import get_user_language

from keyboards.admin_schedule import admin_days_keyboard
from services.lang import t
from services.services import (
    get_service_title_key,
    get_service_price,
    get_service_duration
)

router = Router()

def status_ru(status: str):
    statuses = {
        "pending": "⏳ Ожидает подтверждения",
        "confirmed": "✅ Подтверждена мастером",
        "confirmed_by_client": "💚 Подтверждена клиентом",
        "cancelled": "❌ Отменена",
    }
    return statuses.get(status, status)


def admin_booking_card(b):
    username = f"@{b.username}" if b.username else "нет username"
    phone = b.phone if b.phone else "нет телефона"

    return (
        f"👤 <b>Клиент:</b> {b.client_name}\n"
        f"📞 <b>Телефон:</b> {phone}\n"
        f"💬 <b>Telegram:</b> {username}\n"
        f"💅 <b>Услуга:</b> {t('ru', get_service_title_key(b.service))}\n"
        f"💶 <b>Цена:</b> {get_service_price(b.service)}€\n"
        f"⏱ <b>Длительность:</b> {get_service_duration(b.service)} мин\n"
        f"🗓 <b>Дата:</b> {b.datetime.strftime('%d.%m.%Y')}\n"
        f"⏰ <b>Время:</b> {b.datetime.strftime('%H:%M')}\n"
        f"📌 <b>Статус:</b> {status_ru(b.status)}"
    )


@router.message(F.text == "🆕 Новые записи")
async def new_bookings(message: types.Message):

    if message.from_user.id != int(MASTER_ID):
        return

    db = SessionLocal()

    bookings = db.query(Booking).filter(
        Booking.status == "pending"
    ).order_by(Booking.datetime).all()

    db.close()

    if not bookings:
        await message.answer("Нет новых записей 📭")
        return

    for b in bookings:

        await message.answer(
            f"🆕 <b>Новая запись</b>\n\n"
            f"{admin_booking_card(b)}",
            reply_markup=booking_actions(b.id),
            parse_mode="HTML"
        )


@router.message(F.text == "🗓 Расписание")
async def schedule(message: types.Message):

    if message.from_user.id != int(MASTER_ID):
        return

    await message.answer(
        "Выберите день 🗓",
        reply_markup=admin_days_keyboard()
    )

@router.callback_query(F.data.startswith("admin_day|"))
async def admin_schedule_day(callback: types.CallbackQuery):

    if callback.from_user.id != int(MASTER_ID):
        return

    date_str = callback.data.split("|")[1]
    selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()

    db = SessionLocal()

    bookings = db.query(Booking).filter(
        Booking.status != "cancelled"
    ).order_by(Booking.datetime).all()

    db.close()

    day_bookings = [
        b for b in bookings
        if b.datetime.date() == selected_date
    ]

    if not day_bookings:
        await callback.message.answer("На этот день записей нет 📭")
        await callback.answer()
        return

    await callback.message.answer(
        f"🗓 <b>Расписание на {selected_date.strftime('%d.%m.%Y')}</b>",
        parse_mode="HTML"
    )

    for b in day_bookings:
        await callback.message.answer(
            admin_booking_card(b),
            parse_mode="HTML"
        )

    await callback.answer()

@router.callback_query(F.data.startswith("confirm|"))
async def confirm_booking(callback: types.CallbackQuery):

    booking_id = int(callback.data.split("|")[1])

    db = SessionLocal()
    booking = db.query(Booking).filter(Booking.id == booking_id).first()

    if not booking:
        db.close()
        await callback.answer("Не найдено", show_alert=True)
        return

    booking.status = "confirmed"

    user_id = booking.user_id
    lang = get_user_language(user_id)
    service_name = t(lang, get_service_title_key(booking.service))
    dt = booking.datetime

    db.commit()
    db.close()

    await callback.message.edit_reply_markup(reply_markup=None)

    lang = get_user_language(user_id)

    await callback.bot.send_message(
        user_id,
        f"{t(lang, 'master_confirmed_booking')}\n"
        f"💅 {service_name}\n"
        f"📅 {dt.strftime('%d.%m %H:%M')}\n\n"
        f"{t(lang, 'confirm_booking_question')}",
        reply_markup=types.InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    types.InlineKeyboardButton(
                        text=t(lang, "confirm"),
                        callback_data=f"client_confirm|{booking_id}"
                    ),
                    types.InlineKeyboardButton(
                        text=t(lang, "cancel"),
                        callback_data=f"client_cancel|{booking_id}"
                    ),
                ]
            ]
        )
    )

    await callback.answer("Подтверждено")


@router.callback_query(F.data.startswith("cancel|"))
async def cancel_booking(callback: types.CallbackQuery):

    booking_id = int(callback.data.split("|")[1])

    db = SessionLocal()
    booking = db.query(Booking).filter(Booking.id == booking_id).first()

    if not booking:
        db.close()
        await callback.answer("Не найдено", show_alert=True)
        return

    user_id = booking.user_id
    lang = get_user_language(user_id)
    service_name = t(lang, get_service_title_key(booking.service))
    dt = booking.datetime

    booking.status = "cancelled"

    db.commit()
    db.close()

    await callback.message.edit_reply_markup(reply_markup=None)

    lang = get_user_language(user_id)

    await callback.bot.send_message(
        user_id,
        f"{t(lang, 'master_cancelled_booking')}\n\n"
        f"💅 {service_name}\n"
        f"📅 {dt.strftime('%d.%m %H:%M')}"
    )
    await callback.answer("Отклонено")


@router.callback_query(F.data.startswith("client_confirm|"))
async def client_confirm(callback: types.CallbackQuery):

    booking_id = int(callback.data.split("|")[1])

    db = SessionLocal()
    booking = db.query(Booking).filter(Booking.id == booking_id).first()

    if not booking:
        db.close()
        await callback.answer("Не найдено", show_alert=True)
        return

    booking.status = "confirmed_by_client"

    db.commit()
    db.close()

    lang = get_user_language(callback.from_user.id)

    await callback.message.edit_text(
        t(lang, "you_confirmed_booking")
    )
    await callback.answer()


@router.callback_query(F.data.startswith("client_cancel|"))
async def client_cancel(callback: types.CallbackQuery):

    booking_id = int(callback.data.split("|")[1])

    db = SessionLocal()
    booking = db.query(Booking).filter(Booking.id == booking_id).first()

    if not booking:
        db.close()
        await callback.answer("Не найдено", show_alert=True)
        return

    booking.status = "cancelled"

    db.commit()
    db.close()

    lang = get_user_language(callback.from_user.id)

    await callback.message.edit_text(
        t(lang, "you_cancelled_booking")
    )
    await callback.answer()


@router.message(F.text == "📊 Excel отчёт")
async def export_excel(message: types.Message):

    if message.from_user.id != int(MASTER_ID):
        return

    file_path = export_bookings()

    await message.answer_document(types.FSInputFile(file_path))

@router.message(F.text == "🚨 Форс-отмена")
async def force_cancel_list(message: types.Message):

    if message.from_user.id != int(MASTER_ID):
        return

    db = SessionLocal()

    bookings = db.query(Booking).filter(
        Booking.status != "cancelled"
    ).order_by(Booking.datetime).all()

    db.close()

    if not bookings:
        await message.answer("Нет активных записей 📭")
        return

    for b in bookings:
        await message.answer(
            f"🚨 <b>Форс-отмена</b>\n\n"
            f"{admin_booking_card(b)}",
            reply_markup=types.InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        types.InlineKeyboardButton(
                            text="🚨 Отменить",
                            callback_data=f"force_cancel|{b.id}"
                        )
                    ]
                ]
            ),
            parse_mode="HTML"
        )

@router.callback_query(F.data.startswith("force_cancel|"))
async def force_cancel_booking(callback: types.CallbackQuery):

    booking_id = int(callback.data.split("|")[1])

    db = SessionLocal()

    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        db.close()
        await callback.answer("Запись не найдена", show_alert=True)
        return

    user_id = booking.user_id
    lang = get_user_language(user_id)
    service_name = t(lang, get_service_title_key(booking.service))
    dt = booking.datetime

    booking.status = "cancelled"

    db.commit()
    db.close()

    await callback.message.edit_text("🚨 Запись отменена мастером")

    await callback.bot.send_message(
        user_id,
        f"🚨 Ваша запись отменена мастером\n\n"
        f"💅 {service_name}\n"
        f"📅 {dt.strftime('%d.%m %H:%M')}"
    )

    await callback.answer("Отменено")

@router.callback_query(F.data.startswith("admin_quick|"))
async def admin_quick_schedule(callback: types.CallbackQuery):

    if callback.from_user.id != int(MASTER_ID):
        return

    action = callback.data.split("|")[1]
    today = datetime.now().date()

    db = SessionLocal()

    bookings = db.query(Booking).filter(
        Booking.status != "cancelled"
    ).order_by(Booking.datetime).all()

    db.close()

    if action == "today":
        selected_dates = [today]
        title = "📍 Сегодня"

    elif action == "tomorrow":
        selected_dates = [today + timedelta(days=1)]
        title = "⏭ Завтра"

    else:
        selected_dates = [
            today + timedelta(days=i)
            for i in range(7)
        ]
        title = "📅 Неделя"

    filtered = [
        b for b in bookings
        if b.datetime.date() in selected_dates
    ]

    if not filtered:
        await callback.message.answer("Записей нет 📭")
        await callback.answer()
        return

    await callback.message.answer(
        f"<b>{title}</b>",
        parse_mode="HTML"
    )

    for b in filtered:
        await callback.message.answer(
            admin_booking_card(b),
            parse_mode="HTML"
        )

    await callback.answer()

@router.message(F.text == "⚙️ Настройки записи")
async def booking_settings(message: types.Message):

    if message.from_user.id != int(MASTER_ID):
        return

    await message.answer(
        f"⚙️ Настройки записи\n\n"
        f"{get_booking_status_text()}",
        reply_markup=admin_settings_keyboard()
    )

@router.message(F.text == "⬅️ Назад")
async def back_to_admin_menu(message: types.Message):

    if message.from_user.id != int(MASTER_ID):
        return

    await message.answer(
        "👩‍💼 Панель мастера",
        reply_markup=get_main_menu(message.from_user.id, "ru")
    )

@router.message(F.text == "📅 Открыть запись до даты")
async def open_booking_until(message: types.Message, state: FSMContext):

    if message.from_user.id != int(MASTER_ID):
        return

    await state.set_state(BookingState.open_until)

    today = date.today()
    await message.answer(
        "📅 Выберите дату, до которой открыть запись",
        reply_markup=custom_calendar(today.year, today.month, mode="open_until")
    )

@router.message(F.text == "🚫 Закрыть день")
async def close_day_start(message: types.Message, state: FSMContext):

    if message.from_user.id != int(MASTER_ID):
        return

    await state.set_state(BookingState.close_day)

    today = date.today()
    await message.answer(
        "🚫 Выберите день, который нужно закрыть",
        reply_markup=custom_calendar(today.year, today.month, mode="close_day")
    )

@router.message(F.text == "✅ Открыть закрытый день")
async def open_closed_day_start(message: types.Message, state: FSMContext):

    if message.from_user.id != int(MASTER_ID):
        return

    await state.set_state(BookingState.open_closed_day)

    today = date.today()
    await message.answer(
        "✅ Выберите день, который нужно снова открыть",
        reply_markup=custom_calendar(today.year, today.month, mode="open_closed_day")
    )

@router.message(F.text == "📋 Закрытые дни")
async def closed_days_list(message: types.Message):

    if message.from_user.id != int(MASTER_ID):
        return

    days = get_closed_days()

    if not days:
        await message.answer("Закрытых дней нет ✅")
        return

    text = "📋 Закрытые дни:\n\n"

    for day in days:
        text += f"🚫 {day.strftime('%d.%m.%Y')}\n"

    await message.answer(text)
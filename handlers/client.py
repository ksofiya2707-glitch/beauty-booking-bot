from aiogram import Router, types, F
router = Router()

from sqlalchemy.exc import IntegrityError

from services.custom_calendar import custom_calendar
from services.validators import is_valid_phone
from aiogram.fsm.context import FSMContext
from states.booking import BookingState
from datetime import datetime, date
from config import MASTER_ID

from keyboards.language import language_keyboard
from services.lang import t
from services.user_service import set_user_language, get_user_language

from keyboards.menu import get_main_menu
from keyboards.services import services_keyboard
from aiogram_calendar import SimpleCalendar
from services.services import (
    get_service_duration,
    get_service_title_key,
    get_service_price
)

from services.master_settings import get_booking_open_until

from database.db import SessionLocal
from database.models import Booking

@router.message(F.text == "/start")
async def start(message: types.Message):

    if message.from_user.id == int(MASTER_ID):
        await message.answer(
            t("ru", "start_admin"),
            reply_markup=get_main_menu(message.from_user.id, "ru")
        )
        return

    await message.answer(
        "🌍 Выберите язык / Choose language / Elige idioma:",
        reply_markup=language_keyboard
    )

@router.message(F.text == "/change_language")
async def change_language(message: types.Message):
    lang = get_user_language(message.from_user.id)

    await message.answer(
        t(lang, "choose_language"),
        reply_markup=language_keyboard
    )

@router.message(F.text.in_([
    "🌍 Сменить язык",
    "🌍 Change language",
    "🌍 Cambiar idioma"
]))
async def change_language_button(message: types.Message):
    lang = get_user_language(message.from_user.id)

    await message.answer(
        t(lang, "choose_language"),
        reply_markup=language_keyboard
    )

@router.message(F.text.in_(["🔁 Перенести запись",
                            "🔁 Reschedule",
                            "🔁 Cambiar cita"
                        ]))
async def reschedule_list(message: types.Message):
    lang = get_user_language(message.from_user.id)
    db = SessionLocal()

    bookings = db.query(Booking).filter(
        Booking.user_id == message.from_user.id,
        Booking.status != "cancelled"
    ).order_by(Booking.datetime).all()

    db.close()

    if not bookings:
        await message.answer(t(lang, "no_bookings_to_reschedule"))
        return

    for b in bookings:
        await message.answer(
            f"✨ {t(lang, 'reschedule_title')}\n\n"
            f"💅 {t(lang, get_service_title_key(b.service))}\n"
            f"📅 {b.datetime.strftime('%d.%m %H:%M')}",
            reply_markup=types.InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        types.InlineKeyboardButton(
                            text=t(lang, "reschedule_this"),
                            callback_data=f"reschedule|{b.id}"
                        )
                    ]
                ]
            )
        )


@router.message(F.text.in_(["✨ Записаться",
                            "✨ Book appointment",
                            "✨ Reservar cita"
                        ]))
async def choose_service(message: types.Message):

    lang = get_user_language(message.from_user.id)

    open_until = get_booking_open_until()

    await message.answer(
        f"{t(lang, 'choose_service')}\n\n"
        f"{t(lang, 'booking_available_until')}: {open_until.strftime('%d.%m.%Y')}",
        reply_markup=services_keyboard(lang)
    )

@router.callback_query(F.data.startswith("service|"))
async def choose_service_callback(callback: types.CallbackQuery, state: FSMContext):

    service_name = callback.data.split("|")[1]

    await state.set_state(BookingState.service)
    await state.update_data(service=service_name)

    lang = get_user_language(callback.from_user.id)

    await callback.message.edit_reply_markup(reply_markup=None)

    today = date.today()

    await callback.message.answer(
        t(lang, "choose_date"),
        reply_markup = custom_calendar(today.year, today.month)
    )

    await callback.answer()

@router.callback_query(F.data.startswith("reschedule|"))
async def start_reschedule(callback: types.CallbackQuery, state: FSMContext):
    lang = get_user_language(callback.from_user.id)
    booking_id = int(callback.data.split("|")[1])

    await state.update_data(reschedule_booking_id=booking_id)

    await callback.message.edit_reply_markup(reply_markup=None)

    today = date.today()
    await callback.message.answer(
        t(lang, "choose_new_date"),
        reply_markup=custom_calendar(today.year, today.month)
    )

    await callback.answer()

@router.callback_query(F.data.startswith("slot|"))
async def select_slot(callback: types.CallbackQuery, state: FSMContext):

    dt = datetime.strptime(
        callback.data.split("|")[1],
        "%Y-%m-%d %H:%M"
    )

    lang = get_user_language(callback.from_user.id)

    await state.set_state(BookingState.slot)
    await state.update_data(slot=dt)

    data = await state.get_data()
    reschedule_booking_id = data.get("reschedule_booking_id")

    if reschedule_booking_id:
        db = SessionLocal()

        booking = db.query(Booking).filter(
            Booking.id == reschedule_booking_id
        ).first()

        if not booking:
            db.close()
            await callback.message.answer (t(lang, "booking_not_found"))
            await callback.answer()
            return

        booking.datetime = dt
        booking.status = "pending"

        db.commit()
        db.close()

        await state.clear()

        await callback.message.edit_reply_markup(reply_markup=None)

        await callback.message.answer(
            f"✨ {t(lang, 'booking_rescheduled')}\n\n"
            f"💅 {t(lang, get_service_title_key(booking.service))}\n"
            f"💶 {get_service_price(booking.service)}€\n"
            f"⏱ {get_service_duration(booking.service)} min\n"
            f"📅 {dt.strftime('%d.%m.%Y')}\n"
            f"⏰ {dt.strftime('%H:%M')}\n"
            f"📌 {t(lang, 'status_pending')}"
        )

        await callback.answer()
        return

    await callback.message.edit_reply_markup(reply_markup=None)

    await state.set_state(BookingState.name)

    await callback.message.answer(
        t(lang, "enter_name"),
    )

    await callback.answer()

@router.message(BookingState.name)
async def save_name(message: types.Message, state: FSMContext):

    lang = get_user_language(message.from_user.id)
    await state.update_data(client_name=message.text)

    await state.set_state(BookingState.phone)
    await message.answer(
        t(lang, "enter_phone"),
    )

@router.message(F.text.in_(["❌ Отменить запись",
                            "❌ Cancel booking",
                            "❌ Cancelar cita"
                        ]))
async def cancel_booking_list(message: types.Message):
    lang = get_user_language(message.from_user.id)
    db = SessionLocal()

    bookings = db.query(Booking).filter(
        Booking.user_id == message.from_user.id,
        Booking.status != "cancelled"
    ).order_by(Booking.datetime).all()

    status_map = {
        "pending": t(lang, "status_pending"),
        "confirmed": t(lang, "status_confirmed"),
        "confirmed_by_client": t(lang, "status_confirmed_by_client"),
        "cancelled": t(lang, "status_cancelled"),
    }

    db.close()

    if not bookings:
        await message.answer(t(lang, "no_active_bookings"))
        return

    for b in bookings:
        await message.answer(
            f"💅 {t(lang, get_service_title_key(b.service))}\n"
            f"📅 {b.datetime.strftime('%d.%m %H:%M')}\n"
            f"📌 {status_map.get(b.status, b.status)}",
            reply_markup=types.InlineKeyboardMarkup(
                inline_keyboard=[[
                    types.InlineKeyboardButton(
                        text=t(lang, "cancel_this_booking"),
                        callback_data=f"user_cancel|{b.id}"
                    )
                ]]
            )
        )

@router.message(F.text.in_([
    "📖 Мои записи",
    "📖 My bookings",
    "📖 Mis citas"
]))
async def my_bookings(message: types.Message):
    lang = get_user_language(message.from_user.id)

    db = SessionLocal()

    bookings = db.query(Booking).filter(
        Booking.user_id == message.from_user.id,
        Booking.status != "cancelled"
    ).order_by(Booking.datetime).all()

    db.close()

    if not bookings:
        await message.answer(t(lang, "no_bookings"))
        return

    status_map = {
        "pending": t(lang, "status_pending"),
        "confirmed": t(lang, "status_confirmed"),
        "confirmed_by_client": t(lang, "status_confirmed_by_client"),
        "cancelled": t(lang, "status_cancelled"),
    }

    for b in bookings:
        await message.answer(
            f"✨ {t(lang, 'my_booking_card')}\n\n"
            f"💅 {t(lang, get_service_title_key(b.service))}\n"
            f"⏱ {get_service_duration(b.service)} min\n"
            f"💶 {get_service_price(b.service)}€\n"
            f"📅 {b.datetime.strftime('%d.%m.%Y')}\n"
            f"⏰ {b.datetime.strftime('%H:%M')}\n"
            f"📌 {status_map.get(b.status, b.status)}"
        )

@router.callback_query(F.data.startswith("user_cancel|"))
async def user_cancel(callback: types.CallbackQuery):
    lang = get_user_language(callback.from_user.id)
    booking_id = int(callback.data.split("|")[1])
    db = SessionLocal()
    booking = db.query(Booking).get(booking_id)
    booking.status = "cancelled"

    db.commit()
    db.close()

    await callback.message.edit_text (t(lang, "booking_cancelled"))
    await callback.answer (t(lang, "booking_cancelled"))

@router.message(BookingState.phone)
async def save_phone(message: types.Message, state: FSMContext):
    lang = get_user_language(message.from_user.id)

    phone = message.text

    if not is_valid_phone(phone):
        await message.answer(t(lang, "invalid_phone"))
        return

    data = await state.get_data()

    service = data["service"]
    dt = data["slot"]
    duration = get_service_duration(service)

    from services.booking_service import is_slot_taken

    if is_slot_taken(dt):
        await message.answer(t(lang, "slot_taken"))
        await state.clear()
        return

    db = SessionLocal()

    try:
        with db.begin():
            booking = Booking(
                user_id=message.from_user.id,
                client_name=data["client_name"],
                username=message.from_user.username,
                phone=phone,
                service=service,
                datetime=dt,
                duration=duration,
                status="pending"
            )

            db.add(booking)

    except IntegrityError:
        db.rollback()

        await message.answer(
            t(lang, "slot_taken"),
            reply_markup=get_main_menu(message.from_user.id, lang)
        )
        return

    finally:
        db.close()

    await state.clear()

    await message.answer(
        f"✨ {t(lang, 'booking_created')}\n\n"
        f"💅 {t(lang, get_service_title_key(service))}\n"
        f"💶 {get_service_price(service)}€\n"
        f"⏱ {get_service_duration(service)} min\n"
        f"📅 {dt.strftime('%d.%m.%Y')}\n"
        f"⏰ {dt.strftime('%H:%M')}\n"
        f"📌 {t(lang, 'status_pending')}"
    )

@router.callback_query(F.data.startswith("lang|"))
async def choose_language(callback: types.CallbackQuery, state: FSMContext):

    lang = callback.data.split("|")[1]

    set_user_language(callback.from_user.id, lang)

    await callback.message.answer(
        t(lang, "start_client"),
        reply_markup=get_main_menu(callback.from_user.id, lang)
    )

    await callback.answer()

@router.message(F.text.in_([
    "❌ Отмена",
    "❌ Cancel",
    "❌ Cancelar"
]))
async def cancel_current_action(message: types.Message, state: FSMContext):
    lang = get_user_language(message.from_user.id)

    await state.clear()

    await message.answer(
        t(lang, "action_cancelled"),
        reply_markup=get_main_menu(message.from_user.id, lang)
    )
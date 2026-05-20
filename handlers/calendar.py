from datetime import datetime

from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from services.custom_calendar import custom_calendar
from keyboards.booking import slots_keyboard

from states.booking import BookingState

from services.closed_days import close_day, open_day
from services.master_settings import set_booking_open_until
from services.time_slots import generate_slots
from services.services import get_service_duration
from services.booking_service import get_available_slots
from services.user_service import get_user_language
from services.lang import t

from database.db import SessionLocal
from database.models import Booking

router = Router()


@router.callback_query(F.data == "ignore")
async def calendar_ignore(callback: types.CallbackQuery):
    await callback.answer()


@router.callback_query(F.data.startswith("cal_prev|"))
async def calendar_prev(callback: types.CallbackQuery):

    parts = callback.data.split("|")

    year = int(parts[1])
    month = int(parts[2])
    mode = parts[3] if len(parts) > 3 else "booking"

    month -= 1

    if month == 0:
        month = 12
        year -= 1

    await callback.message.edit_reply_markup(
        reply_markup=custom_calendar(year, month, mode)
    )

    await callback.answer()


@router.callback_query(F.data.startswith("cal_next|"))
async def calendar_next(callback: types.CallbackQuery):

    parts = callback.data.split("|")

    year = int(parts[1])
    month = int(parts[2])
    mode = parts[3] if len(parts) > 3 else "booking"

    month += 1

    if month == 13:
        month = 1
        year += 1

    await callback.message.edit_reply_markup(
        reply_markup=custom_calendar(year, month, mode)
    )

    await callback.answer()


@router.callback_query(F.data.startswith("custom_date|"))
async def process_custom_date(
    callback: types.CallbackQuery,
    state: FSMContext
):
    lang = get_user_language(callback.from_user.id)

    date_str = callback.data.split("|")[1]
    selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()

    current_state = await state.get_state()

    if current_state == BookingState.open_until.state:
        set_booking_open_until(selected_date)

        await state.clear()
        await callback.message.edit_reply_markup(reply_markup=None)

        await callback.message.answer(
            f"✅ Запись открыта до {selected_date.strftime('%d.%m.%Y')}"
        )

        await callback.answer()
        return

    if current_state == BookingState.close_day.state:
        close_day(selected_date)

        await state.clear()
        await callback.message.edit_reply_markup(reply_markup=None)

        await callback.message.answer(
            f"🚫 День закрыт для записи: {selected_date.strftime('%d.%m.%Y')}"
        )

        await callback.answer()
        return

    if current_state == BookingState.open_closed_day.state:
        open_day(selected_date)

        await state.clear()
        await callback.message.edit_reply_markup(reply_markup=None)

        await callback.message.answer(
            f"✅ День снова открыт: {selected_date.strftime('%d.%m.%Y')}"
        )

        await callback.answer()
        return

    await state.update_data(date=selected_date)

    data = await state.get_data()
    reschedule_booking_id = data.get("reschedule_booking_id")

    if reschedule_booking_id:
        db = SessionLocal()

        booking = db.query(Booking).filter(
            Booking.id == reschedule_booking_id
        ).first()

        if not booking:
            db.close()
            await callback.message.answer(t(lang, "booking_not_found"))
            await callback.answer()
            return

        service = booking.service
        db.close()

    else:
        service = data.get("service")

        if not service:
            await callback.message.answer(t(lang, "choose_service_first"))
            await callback.answer()
            return

    duration = get_service_duration(service)

    all_slots = generate_slots()

    slots = [
        slot for slot in all_slots
        if slot.date() == selected_date
    ]

    free_slots = get_available_slots(slots, duration)

    if not free_slots:
        await callback.message.answer(t(lang, "no_slots_for_date"))
        await callback.answer()
        return

    await callback.message.edit_reply_markup(reply_markup=None)

    await callback.message.answer(
        t(lang, "choose_time"),
        reply_markup=slots_keyboard(free_slots)
    )

    await callback.answer()
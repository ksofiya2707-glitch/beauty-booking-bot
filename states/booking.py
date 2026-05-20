from aiogram.fsm.state import StatesGroup, State

class BookingState(StatesGroup):
    service = State()
    date = State()
    slot = State()
    name = State()
    phone = State()

    open_until = State()
    close_day = State()
    open_closed_day = State()
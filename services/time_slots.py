from datetime import datetime, timedelta

WORK_START = 10
WORK_END = 20

OFF_DAYS = [6]  # воскресенье


def is_work_time(dt):
    return (
        dt.weekday() not in OFF_DAYS and
        WORK_START <= dt.hour < WORK_END
    )


def generate_slots(days=60, step_minutes=60):

    slots = []

    today = datetime.now().replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    for d in range(days):

        base_day = today + timedelta(days=d)

        current = base_day.replace(hour=WORK_START)
        end = base_day.replace(hour=WORK_END)

        while current < end:

            if current > datetime.now() and is_work_time(current):
                slots.append(current)

            current += timedelta(minutes=step_minutes)

    return slots
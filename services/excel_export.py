import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

from database.db import SessionLocal
from database.models import Booking
from services.services import get_service_title_key, get_service_price, get_service_duration
from services.lang import t

def status_ru(status: str):
    statuses = {
        "pending": "Ожидает подтверждения",
        "confirmed": "Подтверждена мастером",
        "confirmed_by_client": "Подтверждена клиентом",
        "cancelled": "Отменена",
    }
    return statuses.get(status, status)

def export_bookings():
    db = SessionLocal()

    bookings = db.query(Booking).order_by(Booking.datetime).all()

    data = []

    for b in bookings:
        data.append({
            "Клиент": b.client_name,
            "Телефон": b.phone,
            "Telegram": f"@{b.username}" if b.username else "",
            "Услуга": t("ru", get_service_title_key(b.service)),
            "Цена": f"{get_service_price(b.service)}€",
            "Длительность": f"{get_service_duration(b.service)} мин",
            "Дата": b.datetime.strftime("%d.%m.%Y"),
            "Время": b.datetime.strftime("%H:%M"),
            "Статус": b.status,
        })

    db.close()

    file_path = "bookings_report.xlsx"

    df = pd.DataFrame(data)
    df.to_excel(file_path, index=False)

    wb = load_workbook(file_path)
    ws = wb.active
    ws.title = "Записи"

    header_fill = PatternFill("solid", fgColor="D9EAD3")
    header_font = Font(bold=True)
    thin = Side(border_style="thin", color="CCCCCC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border

    widths = {
        "A": 25,
        "B": 18,
        "C": 22,
        "D": 24,
        "E": 12,
        "F": 18,
        "G": 14,
        "H": 12,
        "I": 26,
    }

    for col, width in widths.items():
        ws.column_dimensions[col].width = width

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="center")
            cell.border = border

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    wb.save(file_path)

    return file_path
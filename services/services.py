SERVICES = {
    "manicure": {
        "duration": 60,
        "price": 35,
        "title_key": "service_manicure",
    },
    "pedicure": {
        "duration": 90,
        "price": 45,
        "title_key": "service_pedicure",
    },
    "extension": {
        "duration": 150,
        "price": 70,
        "title_key": "service_extension",
    },
}


def get_service_duration(service_id: str) -> int:
    service_id = normalize_service(service_id)
    return SERVICES[service_id]["duration"]


def get_service_title_key(service_id: str) -> str:
    service_id = normalize_service(service_id)
    return SERVICES[service_id]["title_key"]

OLD_SERVICE_MAP = {
    "Маникюр": "manicure",
    "Педикюр": "pedicure",
    "Наращивание": "extension",
}


def normalize_service(service: str) -> str:
    return OLD_SERVICE_MAP.get(service, service)

def get_service_price(service_id: str) -> int:
    service_id = normalize_service(service_id)
    return SERVICES[service_id]["price"]
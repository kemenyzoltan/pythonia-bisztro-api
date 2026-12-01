import json
import os
from typing import Dict, Any, List

'''
Útmutató a fájl használatához:

Vendég adatainak lekérdezése:

guest_id = 1
guest = get_guest_by_id(guest_id)
print(f"Vendég adatai: {guest}")

Vendég számlájának (teljes rekord) lekérdezése:

tab = get_tab_by_guest_id(guest_id)
print(f"Vendég számlája: {tab}")

Vendég által rendelt ételek lekérdezése:

dishes = get_dishes_by_guest_id(guest_id)
print(f"Rendelt ételek: {dishes}")

Összes vendég lekérdezése:

guests = get_all_guests()
print(f"Összes vendég: {guests}")

Vendég végösszegének (számlájának) kiszámítása 10% kedvezménnyel:

bill = get_bill(guest_id, 10)
print(f"Számla: {bill}")

A számla kiszámítása (minden összeg két tizedesjegyre kerekítve):
 - subtotal: sum(ár * adag) a számlán lévő ételekre
 - service_charge: a subtotal 12%-a
 - discount_amount: (subtotal + service_charge) * kedvezmény% / 100
 - total: subtotal + service_charge - discount_amount

Hogyan futtasd?

Importáld a függvényeket a filereader.py modulból:

from data.filereader import (
    get_guest_by_id,
    get_tab_by_guest_id,
    get_dishes_by_guest_id,
    get_all_guests,
    get_bill
)

 - Hiba esetén ValuErrort kell dobni, lehetőség szerint ezt a
   kliens oldalon is jelezni kell.

'''

# A JSON fájl elérési útja

JSON_FILE_PATH = os.path.join(os.path.dirname(__file__), "data.json")

SERVICE_CHARGE_PERCENT = 12


def load_json() -> Dict[str, Any]:
    if not os.path.exists(JSON_FILE_PATH):
        return {"Guests": [], "Tabs": []}
    with open(JSON_FILE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_guest_by_id(guest_id: int) -> Dict[str, Any]:
    data = load_json()
    for guest in data.get("Guests", []):
        if guest["id"] == guest_id:
            return guest
    raise ValueError(f"Nincs ilyen vendég ID: {guest_id}")


def get_tab_by_guest_id(guest_id: int) -> Dict[str, Any]:
    data = load_json()
    for tab in data.get("Tabs", []):
        if tab["guest_id"] == guest_id:
            return tab
    raise ValueError(f"Nincs számla a vendéghez (ID: {guest_id})")


def get_dishes_by_guest_id(guest_id: int) -> List[Dict[str, Any]]:
    tab = get_tab_by_guest_id(guest_id)
    return tab.get("dishes", [])


def get_all_guests() -> List[Dict[str, Any]]:
    return load_json().get("Guests", [])


def get_bill(guest_id: int, discount_percent: int = 0) -> Dict[str, Any]:
    tab = get_tab_by_guest_id(guest_id)
    subtotal = sum(dish["price"] * dish["portions"] for dish in tab.get("dishes", []))
    service_charge = subtotal * (SERVICE_CHARGE_PERCENT / 100)
    discount_amount = (subtotal + service_charge) * (discount_percent / 100)
    total = subtotal + service_charge - discount_amount

    return {
        "guest_id": guest_id,
        "table_no": tab["table_no"],
        "subtotal": round(subtotal, 2),
        "service_charge": round(service_charge, 2),
        "discount_percent": discount_percent,
        "discount_amount": round(discount_amount, 2),
        "total": round(total, 2)
    }

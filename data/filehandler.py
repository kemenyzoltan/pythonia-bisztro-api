import copy
import json
import os
from typing import Dict, Any


'''
Útmutató a fájl függvényeinek a használatához

Új vendég hozzáadása:

new_guest = {
    "id": 4,  # Egyedi vendég azonosító
    "name": "Borász Barbara",
    "email": "barbara@pincesor.hu",
    "phone": "+36301112233"
}

Vendég hozzáadása a JSON fájlhoz:

add_guest(new_guest)

Számla (asztal) nyitása egy meglévő vendégnek:

new_tab = {
    "id": 104,  # Egyedi számla azonosító
    "guest_id": 4,  # Az a vendég, akihez a számla tartozik
    "table_no": 15,  # Az asztal száma
    "dishes": []  # Kezdetben üres számla
}

add_tab(new_tab)

Új étel rendelése egy vendég számlájára:

guest_id = 4
new_dish = {
    "dish_id": 205,
    "name": "Halászlé",
    "category": "leves",
    "price": 3290.0,
    "portions": 1
}

add_dish_to_tab(guest_id, new_dish)

Étel módosítása és törlése a számláról:

update_dish_in_tab(guest_id, 205, {...az étel új adatai...})
remove_dish_from_tab(guest_id, 205)

Mentés és visszatöltés tetszőleges (a data könyvtárban lévő) JSON fájlba/fájlból:

data = load_json_file("data.json")
save_json_file(data, "backup.json")

A get_file_path() csak egyszerű fájlnevet fogadjon el (könyvtárak nélkül),
.json kiterjesztéssel, és a data könyvtáron belüli elérési utat adja vissza.

A load_json_file_or_empty() ugyanaz, mint a load_json_file(), de nem létező fájl
esetén üres adatállományt ad vissza: {"Guests": [], "Tabs": []}

Visszatöltés összefésüléssel (merge):

merged = merge_data(current, backup, keep_extra=True)

 - current: a cél (data.json) jelenlegi tartalma, backup: a mentés tartalma
 - a mentésből csak azok a rekordok kerülnek be, amelyek a célban nincsenek meg:
     vendég: azonosító (id) alapján,
     számla: vendég (guest_id) alapján,
     étel: egy mindkét helyen meglévő számlán a dish_id alapján
 - a mindkét helyen meglévő rekordokból a cél (data.json) változata marad meg
 - keep_extra=True: a csak a célban lévő rekordok (vendég, számla, étel) megmaradnak
   keep_extra=False: a csak a célban lévő rekordok törlődnek
 - a bemenő adatokat a függvény nem módosíthatja (másolatot kell készíteni)

A változások összeszámolása (a visszatöltés előtti és utáni állapot összevetése):

changes = diff_counts(old, new)
# {"added":   {"guests": 1, "tabs": 1, "dishes": 3},
#  "removed": {"guests": 0, "tabs": 0, "dishes": 0},
#  "updated": {"guests": 0, "tabs": 0, "dishes": 1}}

 - added: az új állapotban meglévő, a régiben nem szereplő rekordok száma
 - removed: a régi állapotban meglévő, az újból hiányzó rekordok száma
 - updated: a mindkettőben meglévő, de eltérő tartalmú rekordok száma
   (a számlánál az ételek nélkül, csak az id és a table_no számít)
 - az ételeket a (guest_id, dish_id) pár azonosítja

Hogyan használd a fájlt?

Importáld a függvényeket a filehandler.py modulból:

from data.filehandler import (
    add_guest,
    add_tab,
    add_dish_to_tab,
)

 - Hiba esetén ValuErrort kell dobni, lehetőség szerint ezt a
   kliens oldalon is jelezni kell.

'''

DATA_DIR = os.path.dirname(__file__)

JSON_FILE_PATH = os.path.join(DATA_DIR, "data.json")

EMPTY_DATA = {"Guests": [], "Tabs": []}

def load_json() -> Dict[str, Any]:
    return load_json_file("data.json")

def save_json(data: Dict[str, Any]) -> None:
    save_json_file(data, "data.json")

def get_file_path(filename: str) -> str:
    if "/" in filename or "\\" in filename or not filename.endswith(".json"):
        raise ValueError("Érvénytelen fájlnév.")
    return os.path.join(DATA_DIR, filename)

def load_json_file(filename: str) -> Dict[str, Any]:
    path = get_file_path(filename)
    if not os.path.exists(path):
        raise ValueError(f"Fájl nem található: {filename}")
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json_file(data: Dict[str, Any], filename: str) -> None:
    path = get_file_path(filename)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_json_file_or_empty(filename: str) -> Dict[str, Any]:
    try:
        return load_json_file(filename)
    except ValueError:
        return copy.deepcopy(EMPTY_DATA)

def add_guest(guest: Dict[str, Any]) -> None:
    data = load_json()
    if any(g["id"] == guest["id"] for g in data["Guests"]):
        raise ValueError("A vendég azonosító már létezik.")
    data["Guests"].append(guest)
    save_json(data)

def add_tab(tab: Dict[str, Any]) -> None:
    data = load_json()
    if any(t["id"] == tab["id"] for t in data["Tabs"]):
        raise ValueError("A számla azonosító már létezik.")
    if not any(g["id"] == tab["guest_id"] for g in data["Guests"]):
        raise ValueError("A megadott vendég nem létezik.")
    data["Tabs"].append(tab)
    save_json(data)

def add_dish_to_tab(guest_id: int, dish: Dict[str, Any]) -> Dict[str, Any]:
    data = load_json()
    for tab in data["Tabs"]:
        if tab["guest_id"] == guest_id:
            if any(d["dish_id"] == dish["dish_id"] for d in tab["dishes"]):
                raise ValueError("Ez az étel már szerepel a számlán.")
            tab["dishes"].append(dish)
            save_json(data)
            return tab
    raise ValueError("Nem található számla a vendéghez.")

def update_dish_in_tab(guest_id: int, dish_id: int, dish: Dict[str, Any]) -> Dict[str, Any]:
    data = load_json()
    for tab in data["Tabs"]:
        if tab["guest_id"] == guest_id:
            for i, d in enumerate(tab["dishes"]):
                if d["dish_id"] == dish_id:
                    tab["dishes"][i] = dish
                    save_json(data)
                    return tab
            raise ValueError("Az étel nem található a számlán.")
    raise ValueError("Nem található számla a vendéghez.")

def remove_dish_from_tab(guest_id: int, dish_id: int) -> Dict[str, Any]:
    data = load_json()
    for tab in data["Tabs"]:
        if tab["guest_id"] == guest_id:
            for i, d in enumerate(tab["dishes"]):
                if d["dish_id"] == dish_id:
                    del tab["dishes"][i]
                    save_json(data)
                    return tab
            raise ValueError("Az étel nem található a számlán.")
    raise ValueError("Nem található számla a vendéghez.")


def merge_data(current: Dict[str, Any], backup: Dict[str, Any], keep_extra: bool = True) -> Dict[str, Any]:
    merged = copy.deepcopy(current)
    backup_copy = copy.deepcopy(backup)

    if not keep_extra:

        merged["Guests"] = [g for g in merged.get("Guests", []) if
                            any(bg["id"] == g["id"] for bg in backup_copy.get("Guests", []))]
        merged["Tabs"] = [t for t in merged.get("Tabs", []) if
                          any(bt["guest_id"] == t["guest_id"] for bt in backup_copy.get("Tabs", []))]
        for t in merged.get("Tabs", []):
            bt = next((bt for bt in backup_copy.get("Tabs", []) if bt["guest_id"] == t["guest_id"]), None)
            if bt:
                t["dishes"] = [d for d in t.get("dishes", []) if
                               any(bd["dish_id"] == d["dish_id"] for bd in bt.get("dishes", []))]
            else:
                t["dishes"] = []


    current_guest_ids = {g["id"] for g in merged.get("Guests", [])}
    for bg in backup_copy.get("Guests", []):
        if bg["id"] not in current_guest_ids:
            merged.setdefault("Guests", []).append(bg)


    current_tab_guest_ids = {t["guest_id"] for t in merged.get("Tabs", [])}
    for bt in backup_copy.get("Tabs", []):
        if bt["guest_id"] not in current_tab_guest_ids:
            merged.setdefault("Tabs", []).append(bt)
        else:
            mt = next(t for t in merged["Tabs"] if t["guest_id"] == bt["guest_id"])
            current_dish_ids = {d["dish_id"] for d in mt.get("dishes", [])}
            for bd in bt.get("dishes", []):
                if bd["dish_id"] not in current_dish_ids:
                    mt.setdefault("dishes", []).append(bd)

    return merged


def diff_counts(old: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Dict[str, int]]:
    counts = {
        "added": {"guests": 0, "tabs": 0, "dishes": 0},
        "removed": {"guests": 0, "tabs": 0, "dishes": 0},
        "updated": {"guests": 0, "tabs": 0, "dishes": 0}
    }

    old_guests = {g["id"]: g for g in old.get("Guests", [])}
    new_guests = {g["id"]: g for g in new.get("Guests", [])}

    for gid in new_guests:
        if gid not in old_guests:
            counts["added"]["guests"] += 1
        elif new_guests[gid] != old_guests[gid]:
            counts["updated"]["guests"] += 1
    for gid in old_guests:
        if gid not in new_guests:
            counts["removed"]["guests"] += 1

    old_tabs = {t["guest_id"]: t for t in old.get("Tabs", [])}
    new_tabs = {t["guest_id"]: t for t in new.get("Tabs", [])}

    for gid in new_tabs:
        if gid not in old_tabs:
            counts["added"]["tabs"] += 1
        else:
            ot, nt = old_tabs[gid], new_tabs[gid]
            if ot.get("id") != nt.get("id") or ot.get("table_no") != nt.get("table_no"):
                counts["updated"]["tabs"] += 1
    for gid in old_tabs:
        if gid not in new_tabs:
            counts["removed"]["tabs"] += 1

    old_dishes = {(t["guest_id"], d["dish_id"]): d for t in old.get("Tabs", []) for d in t.get("dishes", [])}
    new_dishes = {(t["guest_id"], d["dish_id"]): d for t in new.get("Tabs", []) for d in t.get("dishes", [])}

    for key in new_dishes:
        if key not in old_dishes:
            counts["added"]["dishes"] += 1
        elif new_dishes[key] != old_dishes[key]:
            counts["updated"]["dishes"] += 1
    for key in old_dishes:
        if key not in new_dishes:
            counts["removed"]["dishes"] += 1

    return counts

import os
from typing import Literal, List
from schemas.schema import Guest, Tab, Dish, Bill, DataStore, ReloadResult, MAX_DISCOUNT_PERCENT
from fastapi.responses import JSONResponse
from fastapi import HTTPException, APIRouter
from fastapi import Query
from pydantic import ValidationError
from data.filehandler import add_guest, add_tab, add_dish_to_tab, update_dish_in_tab, remove_dish_from_tab, load_json_file, load_json_file_or_empty, save_json_file, merge_data, diff_counts
from data.filereader import get_guest_by_id, get_tab_by_guest_id, get_dishes_by_guest_id, get_all_guests, get_bill, load_json


'''

Útmutató a fájl használatához:

- Minden route esetén adjuk meg a response_modell értékét (típus)
- Ügyeljünk a típusok megadására
- A függvények visszatérési értéke JSONResponse() legyen
- Minden függvény tartalmazzon hibakezelést, hiba esetén dobjon egy HTTPException-t
- Az adatokat a data.json fájlba kell menteni.
- A HTTP válaszok minden esetben tartalmazzák a
  megfelelő Státus Code-ot, pl. 201 - Created, 200 - OK, 400 - Bad Request,
  404 - Not Found, 409 - Conflict, 422 - Unprocessable Entity
- Az Enum mezőt tartalmazó modelleket model_dump(mode="json") hívással
  alakítsuk JSON-ná, így a kategória szövegként ("leves") kerül a fájlba.

'''



routers = APIRouter()


@routers.post('/addguest', response_model=Guest)
def addguest(guest: Guest):
    try:
        add_guest(guest.model_dump(mode="json"))
        return JSONResponse(status_code=201, content=guest.model_dump(mode="json"))
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


@routers.post('/opentab')
def opentab(guestid: int, tableno: int) -> str:
    try:
        data = load_json()
        new_id = max([t["id"] for t in data.get("Tabs", [])] + [100]) + 1
        new_tab = {"id": new_id, "guest_id": guestid, "table_no": tableno, "dishes": []}
        add_tab(new_tab)
        return JSONResponse(status_code=201, content=f"Számla megnyitva. ID: {new_id}")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@routers.post('/orderdish', response_model=Tab)
def orderdish(guestid: int, dish: Dish):
    try:
        updated_tab = add_dish_to_tab(guestid, dish.model_dump(mode="json"))
        return JSONResponse(status_code=201, content=updated_tab)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@routers.put('/updatedish', response_model=Tab)
def updatedish(guestid: int, dishid: int, dish: Dish):
    try:
        updated_tab = update_dish_in_tab(guestid, dishid, dish.model_dump(mode="json"))
        return JSONResponse(status_code=200, content=updated_tab)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@routers.delete('/canceldish', response_model=Tab)
def canceldish(guestid: int, dishid: int):
    try:
        updated_tab = remove_dish_from_tab(guestid, dishid)
        return JSONResponse(status_code=200, content=updated_tab)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@routers.get('/guest', response_model=Guest)
def guest(guestid: int):
    try:
        g = get_guest_by_id(guestid)
        return JSONResponse(status_code=200, content=g)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@routers.get('/guests', response_model=List[Guest])
def guests():
    g_list = get_all_guests()
    return JSONResponse(status_code=200, content=g_list)


@routers.get('/tab', response_model=Tab)
def tab(guestid: int):
    try:
        t = get_tab_by_guest_id(guestid)
        return JSONResponse(status_code=200, content=t)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@routers.get('/getbill', response_model=Bill)
def getbill(guestid: int, discount: int = 0):
    if discount < 0 or discount > MAX_DISCOUNT_PERCENT:
        raise HTTPException(status_code=400, detail=f"Hibás kedvezmény (0-{MAX_DISCOUNT_PERCENT}%).")
    try:
        b = get_bill(guestid, discount)
        return JSONResponse(status_code=200, content=b)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@routers.post('/save')
def save(source: str = "data.json", dest: str = "backup.json"):
    try:
        data = load_json_file(source)
        save_json_file(data, dest)
        return JSONResponse(status_code=200, content={"message": "Mentés sikeres."})
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@routers.post('/reload', response_model=ReloadResult)
def reload(source: str = "backup.json", dest: str = "data.json", mode: Literal["replace", "merge"] = "replace",
           keep_extra: bool = True):

    source_path = f"data/{source}"

    if not os.path.exists(source_path):
        raise HTTPException(status_code=404, detail="A forrásfájl nem található.")


    try:
        old_data = load_json_file(dest)
        backup_data = load_json_file_or_empty(source)

        if mode == "replace":
            new_data = backup_data
        else:
            new_data = merge_data(old_data, backup_data, keep_extra)

        save_json_file(new_data, dest)
        changes = diff_counts(old_data, new_data)

        result = {
            "message": "Visszatöltés sikeres.",
            "source": source,
            "dest": dest,
            "mode": mode,
            "keep_extra": keep_extra,
            "added": changes.get("added", {"guests": 0, "tabs": 0, "dishes": 0}),
            "removed": changes.get("removed", {"guests": 0, "tabs": 0, "dishes": 0}),
            "updated": changes.get("updated", {"guests": 0, "tabs": 0, "dishes": 0})
        }
        return JSONResponse(status_code=200, content=result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

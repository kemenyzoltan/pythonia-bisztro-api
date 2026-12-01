import re
from enum import Enum
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from typing import List, Literal

'''

Útmutató a fájl használatához:

Az osztályokat a schema alapján ki kell dolgozni.

A schema.py az adatok küldésére és fogadására készített osztályokat tartalmazza.
Az osztályokban az adatok legyenek validálva.
 - az int adatok nem lehetnek negatívak.
 - az email mező csak e-mail formátumot fogadhat el.
 - a telefonszám formátuma: +36 és utána 9 számjegy (pl. +36301234567);
   a szóközöket és kötőjeleket a validálás előtt el kell távolítani.
 - az ár pozitív szám, az adag 1 és 20 közötti egész szám.
 - az asztalszám 1 és 30 közötti egész szám.
 - az étel kategóriája csak a következő értékek egyike lehet:
   "leves", "előétel", "főétel", "desszert", "ital"
   -> készíts hozzá egy Category nevű Enum osztályt (lásd a feladatleírást),
      és a Dish.category mező típusa ez legyen.
 - egy számlán egy étel (dish_id) csak egyszer szerepelhet (modell szintű
   validáció, lásd: @model_validator a feladatleírásban).
 - a teljes adatállomány (DataStore) legyen ellentmondásmentes (modell szintű validáció):
   egyedi vendég- és számla-azonosítók, egy vendégnek legfeljebb egy számlája van, egy
   asztalhoz legfeljebb egy számla tartozik, és minden számla létező vendéghez tartozik.
 - Hiba esetén ValueErrort kell dobni, lehetőség szerint ezt a
   kliens oldalon is jelezni kell.

'''

RestaurantName = 'Pythonia Bisztró'

SERVICE_CHARGE_PERCENT = 12
MAX_TABLE_NO = 30
MAX_PORTIONS = 20
MAX_DISCOUNT_PERCENT = 50


class Category(str, Enum):
    leves = "leves"
    eloetel = "előétel"
    foetel = "főétel"
    desszert = "desszert"
    ital = "ital"


class Dish(BaseModel):
    dish_id: int
    name: str
    category: Category
    price: float = Field(..., gt=0)
    portions: int = Field(..., ge=1, le=MAX_PORTIONS)


class Tab(BaseModel):
    id: int
    guest_id: int
    table_no: int = Field(..., ge=1, le=MAX_TABLE_NO)
    dishes: List[Dish]

    @field_validator('dishes')
    @classmethod
    def check_unique_dishes(cls, dishes):
        dish_ids = [d.dish_id for d in dishes]
        if len(dish_ids) != len(set(dish_ids)):
            raise ValueError("Egy étel (dish_id) csak egyszer szerepelhet a számlán.")
        return dishes


class Guest(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: str

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v):
        v = re.sub(r'\s+', '', v)
        if not re.fullmatch(r'\+36\d{9}', v):
            raise ValueError("A telefonszámnak +36 formátumúnak és 9 számjegyből állónak kell lennie.")
        return v


class Bill(BaseModel):
    guest_id: int
    table_no: int
    subtotal: float
    service_charge: float
    discount_percent: int
    discount_amount: float
    total: float


class DataStore(BaseModel):
    Guests: List[Guest]
    Tabs: List[Tab]

    @model_validator(mode='after')
    def validate_cross_references(self):
        guest_ids = [g.id for g in self.Guests]
        if len(guest_ids) != len(set(guest_ids)):
            raise ValueError("Egyedi vendég azonosítók szükségesek.")

        tab_ids = [t.id for t in self.Tabs]
        if len(tab_ids) != len(set(tab_ids)):
            raise ValueError("Egyedi számla azonosítók szükségesek.")

        tab_guest_ids = [t.guest_id for t in self.Tabs]
        if len(tab_guest_ids) != len(set(tab_guest_ids)):
            raise ValueError("Egy vendégnek legfeljebb egy számlája lehet.")

        tab_table_nos = [t.table_no for t in self.Tabs]
        if len(tab_table_nos) != len(set(tab_table_nos)):
            raise ValueError("Egy asztalhoz legfeljebb egy számla tartozhat.")

        for g_id in tab_guest_ids:
            if g_id not in guest_ids:
                raise ValueError(f"A számlán lévő vendég azonosító ({g_id}) nem létezik.")
        return self


class ChangeCount(BaseModel):
    guests: int
    tabs: int
    dishes: int


class ReloadResult(BaseModel):
    message: str
    source: str
    dest: str
    mode: Literal["replace", "merge"]
    keep_extra: bool
    added: ChangeCount
    removed: ChangeCount
    updated: ChangeCount

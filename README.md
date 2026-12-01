# Bisztró Manager – REST API (Pythonia Bisztró)

Egy **Python** és **FastAPI** alapú backend alkalmazás, amely egy étterem/bisztró menüjének és adatainak kezelésére, módosítására, valamint biztonsági mentések (backup) kezelésére szolgál REST API végpontokon keresztül.

## Főbb funkciók

* **Adatkezelés (CRUD):** Menüelemek és kapcsolódó adatok lekérdezése, hozzáadása, módosítása és törlése JSON formátumban.
* **Biztonsági mentés és visszaállítás:** Adatállományok kezelése `replace` (felülírás) és `merge` (összefésülés) módokkal.
* **Bemenet-validáció és hibakezelés:** Megfelelő HTTP státuszkódok és beszédes hibaüzenetek érvénytelen kérések esetén.
* **Automatikus API dokumentáció:** A FastAPI-nak köszönhetően beépített Swagger UI és ReDoc felület.

## Felhasznált technológiák

* **Python 3**
* **FastAPI** – Webes keretrendszer a REST API-hoz
* **Uvicorn** – ASGI szerver a futtatáshoz
* **JSON** – Adattárolás és adatcsere (`data/`, `backup.json`, `data.json`)
* **Postman** – Végpontok és hibakezelés tesztelése

## Telepítés és futtatás

1. Klónozd a repót:
   ```bash
   git clone https://github.com/kemenyzoltan/pythonia-bisztro-api.git
   cd pythonia-bisztro-api
   ```

2. *(Ajánlott)* Hozz létre és aktiválj egy virtuális környezetet:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate
   ```

3. Telepítsd a szükséges csomagokat:
   ```bash
   pip install fastapi uvicorn
   ```

4. Indítsd el a szervert:
   ```bash
   uvicorn main:app --reload
   ```

## API Dokumentáció

A szerver elindítása után a böngészőben elérhető az interaktív dokumentáció, ahol a végpontok közvetlenül tesztelhetők:

* **Swagger UI:** `http://127.0.0.1:8000/docs`
* **ReDoc:** `http://127.0.0.1:8000/redoc`

## Szerző

**Kemény Zoltán**  
ELTE Informatikai Kar – Programtervező informatikus hallgató  
* GitHub: [@kemenyzoltan](https://github.com/kemenyzoltan)
# main.py
import sqlite3
import json
# import requests
from urllib import request
from datetime import date

DOG_API_BREEDS_URL = "https://api.thedogapi.com/v1/breeds"

DB_PATH = "pets.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Pets (
            id_pet INTEGER PRIMARY KEY AUTOINCREMENT,
            breed_name TEXT NOT NULL,
            name TEXT UNIQUE NOT NULL,
            arrival_date TEXT NOT NULL,
            departure_date TEXT
        );
    """)
    conn.commit()
    conn.close()

def get_breeds():
    try:
        with request.urlopen(DOG_API_BREEDS_URL, timeout=10) as resp:
            if resp.status != 200:
                print(f"Ошибка API: статус {resp.status}")
                return []
            data = resp.read().decode()
            breeds_raw = json.loads(data)
            breeds = []
            for item in breeds_raw:
                bid = item.get("id")
                bname = item.get("name")
                if bid is not None and bname:
                    breeds.append((bid, bname))
            return breeds
    except Exception as e:
        print(f"Ошибка запроса пород: {e}")
        return []

def add_pet(breed_name: str, pet_name: str, arrival_date: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO Pets (breed_name, name, arrival_date)
            VALUES (?, ?, ?)
        """, (breed_name, pet_name, arrival_date))
        conn.commit()
        print(f"Питомец '{pet_name}' породы '{breed_name}' добавлен в приют.")
    except sqlite3.IntegrityError as e:
        print(f"Ошибка: возможно, кличка уже занята или данные некорректны. {e}")
    finally:
        conn.close()

def discharge_pet(pet_name: str, departure_date: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        UPDATE Pets
        SET departure_date = ?
        WHERE name = ? AND (departure_date IS NULL OR departure_date = '')
    """, (departure_date, pet_name))
    if cur.rowcount == 0:
        print(f"Питомец '{pet_name}' не найден или уже был выдан.")
    else:
        conn.commit()
        print(f"Питомец '{pet_name}' выписан из приюта.")
    conn.close()

def list_all_pets():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT name, breed_name, arrival_date, departure_date
        FROM Pets
        ORDER BY arrival_date, name
    """)
    rows = cur.fetchall()
    conn.close()
    return rows

def list_waiting_pets():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT name, breed_name, arrival_date
        FROM Pets
        WHERE departure_date IS NULL
        ORDER BY name
    """)
    rows = cur.fetchall()
    conn.close()
    return rows

def main():
    init_db()
    while True:
        print("\nВыберите команду:")
        print("1: Показать все породы")
        print("2: Добавить питомца")
        print("3: Выписать питомца")
        print("4: Вывести всех питомцев")
        print("5: Показать ожидающих хозяев")
        print("6: Выйти")
        choice = input("Введите номер команды: ").strip()
        if choice == "1":
            breeds = get_breeds()
            if breeds:
                for bid, name in breeds:
                    print(f"{name} ({bid})")
            else:
                print("Не удалось получить список пород.")
        elif choice == "2":
            breed = input("Введите название породы: ").strip()
            name = input("Введите кличку питомца: ").strip()
            arrival = date.today().isoformat()
            add_pet(breed, name, arrival)
        elif choice == "3":
            name = input("Введите кличку питомца для выписки: ").strip()
            depart = date.today().isoformat()
            discharge_pet(name, depart)
        elif choice == "4":
            rows = list_all_pets()
            for r in rows:
                name, breed, arrival, departure = r
                print(f"Имя: {name}, Порода: {breed}, Прибыл: {arrival}, Выбыл: {departure}")
        elif choice == "5":
            rows = list_waiting_pets()
            for r in rows:
                name, breed, arrival = r
                print(f"Имя: {name}, Порода: {breed}, Прибыл: {arrival}")
        elif choice == "6":
            break
        else:
            print("Некорректный выбор. Попробуйте снова.")

if __name__ == "__main__":
    main()
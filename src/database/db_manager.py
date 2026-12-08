# src/database/db_manager.py
import sqlite3
from typing import List, Dict, Any


class DBManager:
    def __init__(self, db_path: str = "is_fleet_management.db"):
        self.db_path = db_path
        self.init_database()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_database(self):
        """Создание таблиц и начальное наполнение тестовыми данными (по 5 записей)"""
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS garages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    box_number TEXT NOT NULL UNIQUE,
                    address TEXT NOT NULL,
                    capacity INTEGER NOT NULL DEFAULT 1
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS drivers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    license_number TEXT NOT NULL UNIQUE,
                    category TEXT NOT NULL
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS vehicles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    plate_number TEXT NOT NULL UNIQUE,
                    model TEXT NOT NULL,
                    garage_id INTEGER NOT NULL REFERENCES garages(id) ON DELETE RESTRICT,
                    driver_id INTEGER NOT NULL REFERENCES drivers(id) ON DELETE RESTRICT,
                    mileage INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'На линии'
                );
            """)

            # Первичное наполнение справочников, если они пусты
            cur.execute("SELECT COUNT(*) FROM garages;")
            if cur.fetchone()[0] == 0:
                cur.executemany(
                    "INSERT INTO garages (box_number, address, capacity) VALUES (?, ?, ?);",
                    [
                        ("Бокс №1", "ул. Транспортная, 12", 4),
                        ("Бокс №2", "ул. Транспортная, 12", 4),
                        ("Бокс №3 (Грузовой)", "ул. Промышленная, 5", 2),
                        ("Бокс №4 (Ремзона)", "ул. Промышленная, 5", 3),
                        ("Открытая стоянка А", "пр. Свободный, 88", 10),
                    ]
                )
                cur.executemany(
                    "INSERT INTO drivers (full_name, license_number, category) VALUES (?, ?, ?);",
                    [
                        ("Иванов Сергей Петрович", "24 18 450112", "B, C"),
                        ("Смирнов Алексей Николаевич", "24 19 889204", "B, C, E"),
                        ("Кузнецов Дмитрий Викторович", "24 20 112934", "B"),
                        ("Попов Андрей Владимирович", "24 17 773410", "B, C, D"),
                        ("Соколов Максим Игоревич", "24 21 904521", "B, C"),
                    ]
                )
                cur.executemany(
                    """INSERT INTO vehicles (plate_number, model, garage_id, driver_id, mileage, status)
                       VALUES (?, ?, ?, ?, ?, ?);""",
                    [
                        ("А123ВС124", "ГАЗель NEXT (фургон)", 1, 1, 84500, "На линии"),
                        ("Е456КМ124", "КАМАЗ-65115", 3, 2, 142300, "На линии"),
                        ("О789ТХ124", "Lada Largus", 2, 3, 51200, "На линии"),
                        ("М321РН124", "ПАЗ-3204 (служебный)", 4, 4, 198400, "На ТО"),
                        ("К654УЕ124", "Hyundai Solaris", 5, 5, 39100, "В резерве"),
                    ]
                )
            conn.commit()

    def fetch_all_vehicles(self) -> List[Dict[str, Any]]:
        """Выборка реестра автомобилей с объединением справочников (JOIN)"""
        query = """
            SELECT v.id, v.plate_number, v.model, g.box_number, d.full_name, v.mileage, v.status
            FROM vehicles v
            JOIN garages g ON v.garage_id = g.id
            JOIN drivers d ON v.driver_id = d.id
            ORDER BY v.id ASC;
        """
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(query)
            return [dict(row) for row in cur.fetchall()]

    def insert_vehicle(self, plate: str, model: str, garage_id: int, driver_id: int, mileage: int, status: str):
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO vehicles (plate_number, model, garage_id, driver_id, mileage, status)
                VALUES (?, ?, ?, ?, ?, ?);
            """, (plate, model, garage_id, driver_id, mileage, status))
            conn.commit()

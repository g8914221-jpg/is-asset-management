# src/gui/fleet_app.py
import os
import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox
)

# Добавляем корневую папку src в путь поиска модулей
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from database.db_manager import DBManager


class FleetApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ИС Автоматизация автопарка (БД SQLite + DAL) | ККОТиП")
        self.resize(1020, 580)

        try:
            self.db = DBManager()
        except Exception as e:
            QMessageBox.critical(
                self,
                "Критический сбой БД",
                f"Не удалось инициализировать базу данных:\n{e}"
            )
            sys.exit(1)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Панель инструментов
        top_panel = QHBoxLayout()
        self.btn_refresh = QPushButton("🔄 Обновить из базы")
        self.btn_refresh.setStyleSheet(
            "background-color: #2563eb; color: white; font-weight: bold; padding: 6px 12px;"
        )
        self.btn_refresh.clicked.connect(self.load_data)
        top_panel.addWidget(self.btn_refresh)
        top_panel.addStretch()
        layout.addLayout(top_panel)

        # Таблица реестра автомобилей
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "Гос. номер",
            "Модель ТС",
            "Гараж / Бокс",
            "Закрепленный водитель",
            "Пробег (км)",
            "Статус"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        self.load_data()

    def load_data(self):
        try:
            records = self.db.fetch_all_vehicles()
            self.table.setRowCount(0)
            for row_idx, r in enumerate(records):
                self.table.insertRow(row_idx)
                self.table.setItem(row_idx, 0, QTableWidgetItem(r["plate_number"]))
                self.table.setItem(row_idx, 1, QTableWidgetItem(r["model"]))
                self.table.setItem(row_idx, 2, QTableWidgetItem(r["box_number"]))
                self.table.setItem(row_idx, 3, QTableWidgetItem(r["full_name"]))
                self.table.setItem(row_idx, 4, QTableWidgetItem(f"{r['mileage']:,}".replace(",", " ")))
                self.table.setItem(row_idx, 5, QTableWidgetItem(r["status"]))

            self.statusBar().showMessage(
                f"Данные успешно загружены из БД. Всего транспортных средств: {len(records)}"
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Ошибка выполнения запроса",
                f"Сбой при считывании данных:\n{e}"
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FleetApp()
    window.show()
    sys.exit(app.exec())

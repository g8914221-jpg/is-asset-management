import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QDialog, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QLineEdit, QSpinBox, QDateEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox
)
from PyQt6.QtCore import pyqtSignal, Qt, QDate


# ================= 1. МОДАЛЬНОЕ ДИАЛОГОВОЕ ОКНО =================
class ItemEditDialog(QDialog):
    # Сигнал передает словарь с валидированными данными объекта
    data_submitted = pyqtSignal(dict)

    def __init__(self, parent=None, item_data=None):
        super().__init__(parent)
        self.setWindowTitle("Карточка лицензии ПО")
        self.setFixedSize(460, 340)
        self.setModal(True)  # Модальный режим

        self.is_edit_mode = item_data is not None

        layout = QVBoxLayout(self)

        # Поле 1: Лицензионный ключ
        layout.addWidget(QLabel("Лицензионный ключ:"))
        self.txt_key = QLineEdit(self)
        self.txt_key.setPlaceholderText("Например: XXXX-YYYY-ZZZZ-2026")
        layout.addWidget(self.txt_key)

        # Поле 2: Название ПО
        layout.addWidget(QLabel("Название программного обеспечения:"))
        self.txt_software = QLineEdit(self)
        self.txt_software.setPlaceholderText("Введите полное наименование ПО...")
        layout.addWidget(self.txt_software)

        # Поле 3: Кол-во активаций
        layout.addWidget(QLabel("Количество активаций:"))
        self.spin_activations = QSpinBox(self)
        self.spin_activations.setRange(1, 10000)
        self.spin_activations.setValue(1)
        layout.addWidget(self.spin_activations)

        # Поле 4: Дата истечения срока
        layout.addWidget(QLabel("Дата истечения срока действия:"))
        self.date_expire = QDateEdit(self)
        self.date_expire.setCalendarPopup(True)
        self.date_expire.setDisplayFormat("dd.MM.yyyy")
        self.date_expire.setDate(QDate.currentDate().addYears(1))
        layout.addWidget(self.date_expire)

        # Кнопки диалога
        btn_box = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить", self)
        self.btn_cancel = QPushButton("Отмена", self)
        self.btn_save.setStyleSheet(
            "background-color: #2563eb; color: white; font-weight: bold; padding: 6px;"
        )

        self.btn_save.clicked.connect(self.on_save)
        self.btn_cancel.clicked.connect(self.reject)

        btn_box.addWidget(self.btn_save)
        btn_box.addWidget(self.btn_cancel)
        layout.addLayout(btn_box)

        # Заполнение полей, если открыт режим редактирования
        if self.is_edit_mode:
            self.txt_key.setText(item_data.get("key", ""))
            self.txt_key.setEnabled(False)  # Лицензионный ключ менять нельзя
            self.txt_software.setText(item_data.get("software", ""))
            self.spin_activations.setValue(int(item_data.get("activations", 1)))
            parsed_date = QDate.fromString(item_data.get("expire_date", ""), "dd.MM.yyyy")
            if parsed_date.isValid():
                self.date_expire.setDate(parsed_date)

    def on_save(self):
        lic_key = self.txt_key.text().strip()
        software = self.txt_software.text().strip()

        if not lic_key or not software:
            QMessageBox.warning(
                self,
                "Ошибка ввода",
                "Поля «Лицензионный ключ» и «Название ПО» обязательны для заполнения!"
            )
            return

        record = {
            "key": lic_key,
            "software": software,
            "activations": str(self.spin_activations.value()),
            "expire_date": self.date_expire.date().toString("dd.MM.yyyy")
        }
        self.data_submitted.emit(record)  # Отправка сигнала в главное окно
        self.accept()


# ================= 2. ГЛАВНОЕ ОКНО РЕЕСТРА ИС =================
class MultiWindowApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ИС «Учет лицензий программного обеспечения» - ЛПЗ №5")
        self.resize(920, 580)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Панель действий
        action_layout = QHBoxLayout()
        self.btn_add = QPushButton("➕ Добавить запись")
        self.btn_edit = QPushButton("✏ Редактировать выбранную")
        self.btn_delete = QPushButton("🗑 Удалить")

        self.btn_add.setStyleSheet(
            "background-color: #16a34a; color: white; font-weight: bold; padding: 6px;"
        )
        self.btn_edit.setStyleSheet(
            "background-color: #3b82f6; color: white; padding: 6px;"
        )
        self.btn_delete.setStyleSheet(
            "background-color: #ef4444; color: white; padding: 6px;"
        )

        self.btn_add.clicked.connect(self.open_add_dialog)
        self.btn_edit.clicked.connect(self.open_edit_dialog)
        self.btn_delete.clicked.connect(self.delete_selected)

        action_layout.addWidget(self.btn_add)
        action_layout.addWidget(self.btn_edit)
        action_layout.addWidget(self.btn_delete)
        action_layout.addStretch()
        main_layout.addLayout(action_layout)

        # Таблица реестра
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([
            "Лицензионный ключ",
            "Название ПО",
            "Кол-во активаций",
            "Дата истечения срока"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        main_layout.addWidget(self.table)

        # Строка состояния
        self.statusBar().showMessage("Реестр лицензий инициализирован. Записей: 0")

    def open_add_dialog(self):
        dialog = ItemEditDialog(self)
        dialog.data_submitted.connect(self.handle_add_record)
        dialog.exec()

    def handle_add_record(self, data):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(data["key"]))
        self.table.setItem(row, 1, QTableWidgetItem(data["software"]))
        self.table.setItem(row, 2, QTableWidgetItem(data["activations"]))
        self.table.setItem(row, 3, QTableWidgetItem(data["expire_date"]))
        self.statusBar().showMessage(
            f"Добавлена лицензия: {data['key']} | Всего записей: {self.table.rowCount()}"
        )

    def open_edit_dialog(self):
        curr_row = self.table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите строку для редактирования в таблице!")
            return

        current_data = {
            "key": self.table.item(curr_row, 0).text(),
            "software": self.table.item(curr_row, 1).text(),
            "activations": self.table.item(curr_row, 2).text(),
            "expire_date": self.table.item(curr_row, 3).text()
        }

        dialog = ItemEditDialog(self, item_data=current_data)
        dialog.data_submitted.connect(
            lambda updated_data: self.handle_update_record(curr_row, updated_data)
        )
        dialog.exec()

    def handle_update_record(self, row, data):
        self.table.setItem(row, 1, QTableWidgetItem(data["software"]))
        self.table.setItem(row, 2, QTableWidgetItem(data["activations"]))
        self.table.setItem(row, 3, QTableWidgetItem(data["expire_date"]))
        self.statusBar().showMessage(f"Обновлена лицензия: {data['key']}")

    def delete_selected(self):
        curr_row = self.table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите строку для удаления!")
            return
        lic_key = self.table.item(curr_row, 0).text()
        confirm = QMessageBox.question(
            self,
            "Подтверждение",
            f"Вы действительно хотите удалить лицензию {lic_key}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            self.table.removeRow(curr_row)
            self.statusBar().showMessage(
                f"Удалена лицензия: {lic_key} | Всего записей: {self.table.rowCount()}"
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MultiWindowApp()
    window.show()
    sys.exit(app.exec())

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLabel, QTextEdit, QToolBar, QStatusBar, QMessageBox
)
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtCore import Qt


class MenuSystemWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ЛПЗ №4: Навигация и меню ИС ККОТиП (Вариант 1)")
        self.resize(850, 550)

        # Центральный виджет - рабочий журнал операций
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        layout.addWidget(QLabel("Журнал команд оператора информационной системы:"))
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        layout.addWidget(self.log_area)

        # Инициализация строки состояния
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Система готова. Ожидание команды пользователя...")

        # Построение меню и тулбара
        self.create_actions()
        self.create_menus()
        self.create_toolbars()

    def create_actions(self):
        # 1. Действие 'Новая запись'
        self.act_new = QAction("&Новая запись", self)
        self.act_new.setShortcut(QKeySequence("Ctrl+N"))
        self.act_new.setStatusTip("Создать новую запись в журнале учета")
        self.act_new.triggered.connect(lambda: self.log_action("Вызвана команда: [Создать запись]"))

        # 2. Действие 'Сохранить'
        self.act_save = QAction("&Сохранить", self)
        self.act_save.setShortcut(QKeySequence("Ctrl+S"))
        self.act_save.setStatusTip("Зафиксировать изменения в базе данных")
        self.act_save.triggered.connect(lambda: self.log_action("Вызвана команда: [Сохранить в БД]"))

        # 3. Действие 'Очистить журнал'
        self.act_clear = QAction("&Очистить журнал", self)
        self.act_clear.setShortcut(QKeySequence("Ctrl+L"))
        self.act_clear.setStatusTip("Очистить поле журнала команд")
        self.act_clear.triggered.connect(self.log_area.clear)

        # 4. Двухпозиционное действие 'Заблокировать интерфейс'
        self.act_readonly = QAction("Заблокировать интерфейс", self)
        self.act_readonly.setCheckable(True)
        self.act_readonly.setStatusTip("Переключить режим блокировки команд редактирования")
        self.act_readonly.triggered.connect(self.toggle_mode)

        # 5. Выход
        self.act_exit = QAction("&Выход из системы", self)
        self.act_exit.setShortcut(QKeySequence("Ctrl+Q"))
        self.act_exit.setStatusTip("Завершить работу с информационной системой")
        self.act_exit.triggered.connect(self.close)

        # 6. Индивидуальные действия Варианта 1 (Меню 'Складской учет')
        self.act_receipt = QAction("&Оприходование", self)
        self.act_receipt.setStatusTip("Оформить приход нового оборудования на склад")
        self.act_receipt.triggered.connect(lambda: self.log_action("Складской учет: [Оприходование ТМЦ]"))

        self.act_writeoff = QAction("&Списание", self)
        self.act_writeoff.setStatusTip("Оформить акт списания изношенного инвентаря")
        self.act_writeoff.triggered.connect(lambda: self.log_action("Складской учет: [Списание ТМЦ]"))

        self.act_inventory = QAction("&Инвентаризация", self)
        self.act_inventory.setStatusTip("Запустить сверку фактических остатков на складе")
        self.act_inventory.triggered.connect(lambda: self.log_action("Складской учет: [Инвентаризация склада]"))

        self.act_recalc = QAction("&Быстрый пересчет остатков", self)
        self.act_recalc.setShortcut(QKeySequence("Ctrl+Shift+R"))
        self.act_recalc.setStatusTip("Выполнить мгновенный пересчет складских остатков")
        self.act_recalc.triggered.connect(
            lambda: self.log_action("Складской учет: [Быстрый пересчет остатков (Ctrl+Shift+R) выполнен]")
        )

    def create_menus(self):
        menu_bar = self.menuBar()

        # Меню 'Файл'
        file_menu = menu_bar.addMenu("&Файл")
        file_menu.addAction(self.act_new)
        file_menu.addAction(self.act_save)
        file_menu.addSeparator()

        # Вложенное подменю 'Экспорт отчета...'
        export_sub = file_menu.addMenu("Экспорт отчета...")
        act_exp_excel = QAction("В формат MS Excel (.xlsx)", self)
        act_exp_excel.triggered.connect(lambda: self.log_action("Экспорт в Excel завершен"))
        act_exp_pdf = QAction("В формат PDF (.pdf)", self)
        act_exp_pdf.triggered.connect(lambda: self.log_action("Экспорт в PDF завершен"))
        export_sub.addAction(act_exp_excel)
        export_sub.addAction(act_exp_pdf)

        file_menu.addSeparator()
        file_menu.addAction(self.act_exit)

        # Профильное меню Варианта 1: 'Складской учет'
        warehouse_menu = menu_bar.addMenu("&Складской учет")
        warehouse_menu.addAction(self.act_receipt)
        warehouse_menu.addAction(self.act_writeoff)
        warehouse_menu.addAction(self.act_inventory)
        warehouse_menu.addSeparator()
        warehouse_menu.addAction(self.act_recalc)

        # Меню 'Правка'
        edit_menu = menu_bar.addMenu("&Правка")
        edit_menu.addAction(self.act_clear)
        edit_menu.addAction(self.act_readonly)

        # Меню 'Справка'
        help_menu = menu_bar.addMenu("&Справка")
        act_about = QAction("&О системе...", self)
        act_about.triggered.connect(self.show_about)
        help_menu.addAction(act_about)

    def create_toolbars(self):
        toolbar = QToolBar("Панель быстрого доступа")
        toolbar.setMovable(True)
        self.addToolBar(toolbar)

        toolbar.addAction(self.act_new)
        toolbar.addAction(self.act_save)
        toolbar.addSeparator()
        toolbar.addAction(self.act_recalc)
        toolbar.addSeparator()
        toolbar.addAction(self.act_clear)

    def log_action(self, message):
        self.log_area.append(message)
        self.status.showMessage(f"Статус: {message}", 4000)

    def toggle_mode(self, checked):
        state = "ВКЛЮЧЕН" if checked else "ОТКЛЮЧЕН"
        self.act_new.setEnabled(not checked)
        self.act_save.setEnabled(not checked)
        self.log_action(f"Режим блокировки: {state}")

    def show_about(self):
        QMessageBox.information(
            self,
            "О системе",
            "Информационная система ККОТиП (Подсистема складского учета)\nВерсия 1.0 (PyQt6 Architecture)"
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MenuSystemWindow()
    win.show()
    sys.exit(app.exec())

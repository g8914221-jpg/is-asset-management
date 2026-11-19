import sys
import re
import string
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QLineEdit, QTextEdit, QPushButton,
    QMessageBox
)
from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator


class TextAppWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ЛПЗ №2: Текстовые компоненты ИС (Вариант 1)")
        self.resize(750, 520)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # 1. Заголовок
        lbl_title = QLabel("Регистрация карточки учета сервера в ИС")
        lbl_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1e3a8a; margin-bottom: 10px;")
        main_layout.addWidget(lbl_title)

        # 2. Однострочное поле ввода с валидатором (Вариант 1: SRV-0000)
        main_layout.addWidget(QLabel("Инвентарный номер сервера (Формат: SRV-1234):"))
        self.txt_code = QLineEdit()
        self.txt_code.setPlaceholderText("Введите инвентарный номер (например, SRV-1024)...")
        regex = QRegularExpression(r"^SRV-[0-9]{4}$")
        self.txt_code.setValidator(QRegularExpressionValidator(regex, self.txt_code))
        main_layout.addWidget(self.txt_code)

        # 3. Поле ввода пароля
        main_layout.addWidget(QLabel("Пароль администратора сервера:"))
        self.txt_pass = QLineEdit()
        self.txt_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_pass.setPlaceholderText("Введите надежный пароль...")
        main_layout.addWidget(self.txt_pass)

        # 4. Многострочное поле для примечаний (QTextEdit)
        main_layout.addWidget(QLabel("Техническое описание / Примечание по серверу:"))
        self.txt_notes = QTextEdit()
        self.txt_notes.setPlaceholderText("Введите подробное описание конфигурации или инцидента...")
        self.txt_notes.textChanged.connect(self.update_stats)
        main_layout.addWidget(self.txt_notes)

        # 5. Метка статистики текста (с предложениями и знаками препинания по Варианту 1)
        self.lbl_stats = QLabel("Символов: 0 | Слов: 0 | Строк: 0 | Предложений: 0 | Знаков препинания: 0")
        self.lbl_stats.setStyleSheet("color: #475569; font-style: italic;")
        main_layout.addWidget(self.lbl_stats)

        # 6. Кнопки действий
        btn_layout = QHBoxLayout()
        self.btn_process = QPushButton("Сохранить и обработать")
        self.btn_clear = QPushButton("Очистить поля")

        self.btn_process.setStyleSheet("background-color: #2563eb; color: white; padding: 6px; font-weight: bold;")
        self.btn_clear.setStyleSheet("background-color: #e2e8f0; color: #1e293b; padding: 6px;")

        self.btn_process.clicked.connect(self.on_process)
        self.btn_clear.clicked.connect(self.on_clear)

        btn_layout.addWidget(self.btn_process)
        btn_layout.addWidget(self.btn_clear)
        main_layout.addLayout(btn_layout)

    def update_stats(self):
        text = self.txt_notes.toPlainText()
        char_count = len(text)
        word_count = len(text.split()) if text.strip() else 0
        line_count = len(text.splitlines()) if text.strip() else 0

        # Подсчет предложений и знаков препинания (Вариант 1)
        sentence_count = len(re.findall(r'[.!?]+', text)) if text.strip() else 0
        punct_chars = string.punctuation + "«»—"
        punct_count = sum(1 for ch in text if ch in punct_chars)

        self.lbl_stats.setText(
            f"Символов: {char_count} | Слов: {word_count} | Строк: {line_count} | "
            f"Предложений: {sentence_count} | Знаков препинания: {punct_count}"
        )

    def on_process(self):
        code = self.txt_code.text()
        if not self.txt_code.hasAcceptableInput():
            QMessageBox.warning(
                self,
                "Ошибка валидации",
                "Инвентарный номер сервера не соответствует формату 'SRV-1234'!"
            )
            return
        QMessageBox.information(
            self,
            "Успех",
            f"Карточка сервера {code} успешно принята к обработке!"
        )

    def on_clear(self):
        self.txt_code.clear()
        self.txt_pass.clear()
        self.txt_notes.clear()
        self.update_stats()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = TextAppWindow()
    win.show()
    sys.exit(app.exec())
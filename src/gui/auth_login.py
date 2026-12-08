# src/gui/auth_login.py
import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt

class AuthLoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Авторизация в ИС | ККОТиП")
        self.setFixedSize(400, 260)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        title = QLabel("Вход в информационную систему")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 6px;")
        layout.addWidget(title)

        layout.addWidget(QLabel("Логин пользователя:"))
        self.txt_login = QLineEdit()
        self.txt_login.setPlaceholderText("Введите логин (например: admin)")
        layout.addWidget(self.txt_login)

        layout.addWidget(QLabel("Пароль:"))
        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Введите пароль...")
        self.txt_password.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.txt_password)

        self.btn_login = QPushButton("Войти в систему")
        self.btn_login.setStyleSheet(
            "background-color: #2563eb; color: white; font-weight: bold; padding: 8px;"
        )
        self.btn_login.clicked.connect(self.check_credentials)
        layout.addWidget(self.btn_login)

    def check_credentials(self):
        login = self.txt_login.text().strip()
        password = self.txt_password.text().strip()

        if not login or not password:
            QMessageBox.warning(self, "Ошибка ввода", "Заполните поля логина и пароля!")
            return

        if login == "admin" and password == "12345":
            QMessageBox.information(self, "Успешный вход", f"Добро пожаловать, {login}!")
        else:
            QMessageBox.critical(self, "Ошибка авторизации", "Неверный логин или пароль!")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = AuthLoginWindow()
    win.show()
    sys.exit(app.exec())

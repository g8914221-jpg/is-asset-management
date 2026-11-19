import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QPushButton

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ИС «Учет склада оборудования колледжа» - ЛПЗ №1")
        self.resize(700, 450)
        
        # Центральный контейнер
        container = QWidget()
        layout = QVBoxLayout(container)
        
        self.lbl_info = QLabel("Статус: Система склада инициализирована в виртуальном окружении venv")
        self.btn_check = QPushButton("Рассчитать стоимость инвентаря с НДС (Отладка)")
        self.btn_check.clicked.connect(self.on_btn_click)
        
        layout.addWidget(self.lbl_info)
        layout.addWidget(self.btn_check)
        self.setCentralWidget(container)
        
    def on_btn_click(self):
        items_count = 15       
        base_price = 1000.0    
        vat_rate = 1.20        
        total_cost = 0.0
        
        for i in range(1, items_count + 1):
            item_price_with_vat = (base_price * i) * vat_rate
            total_cost += item_price_with_vat  
            
        self.lbl_info.setText(f"Итоговая стоимость 15 ед. инвентаря с НДС 20%: {total_cost:.2f} руб.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
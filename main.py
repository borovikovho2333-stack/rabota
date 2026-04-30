import sys
import json
import os
from datetime import datetime
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLineEdit, QComboBox, QDateEdit, 
                             QPushButton, QTableWidget, QTableWidgetItem, 
                             QLabel, QMessageBox, QHeaderView)
from PyQt6.QtCore import QDate, Qt

class ExpenseTracker(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Expense Tracker — Боровиков Илья")
        self.resize(800, 600)
        self.data_file = "expenses.json"
        self.expenses = self.load_data()
        
        self.init_ui()
        self.update_table(self.expenses)

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # --- Форма ввода ---
        input_layout = QHBoxLayout()
        
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Сумма")
        
        self.category_input = QComboBox()
        self.category_input.addItems(["Еда", "Транспорт", "Развлечения", "Здоровье", "Прочее"])
        
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        
        add_btn = QPushButton("Добавить расход")
        add_btn.clicked.connect(self.add_expense)
        
        input_layout.addWidget(QLabel("Сумма:"))
        input_layout.addWidget(self.amount_input)
        input_layout.addWidget(QLabel("Категория:"))
        input_layout.addWidget(self.category_input)
        input_layout.addWidget(QLabel("Дата:"))
        input_layout.addWidget(self.date_input)
        input_layout.addWidget(add_btn)

        # --- Фильтры ---
        filter_layout = QHBoxLayout()
        self.filter_category = QComboBox()
        self.filter_category.addItems(["Все категории", "Еда", "Транспорт", "Развлечения", "Здоровье", "Прочее"])
        self.filter_category.currentTextChanged.connect(self.apply_filters)
        
        self.filter_btn = QPushButton("Отфильтровать")
        self.filter_btn.clicked.connect(self.apply_filters)

        filter_layout.addWidget(QLabel("Фильтр по категории:"))
        filter_layout.addWidget(self.filter_category)
        
        # --- Таблица ---
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Сумма", "Категория", "Дата"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # --- Итог ---
        self.total_label = QLabel("Итого за период: 0.00")
        self.total_label.setStyleSheet("font-weight: bold; font-size: 14px;")

        main_layout.addLayout(input_layout)
        main_layout.addLayout(filter_layout)
        main_layout.addWidget(self.table)
        main_layout.addWidget(self.total_label)

    def add_expense(self):
        try:
            amount = float(self.amount_input.text())
            if amount <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Введите положительное число в поле 'Сумма'")
            return

        entry = {
            "amount": amount,
            "category": self.category_input.currentText(),
            "date": self.date_input.date().toString("yyyy-MM-dd")
        }
        
        self.expenses.append(entry)
        self.save_data()
        self.apply_filters()
        self.amount_input.clear()

    def apply_filters(self):
        category = self.filter_category.currentText()
        filtered = []
        
        for exp in self.expenses:
            cat_match = (category == "Все категории" or exp["category"] == category)
            if cat_match:
                filtered.append(exp)
        
        self.update_table(filtered)

    def update_table(self, data_list):
        self.table.setRowCount(0)
        total = 0
        for row_data in data_list:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(f"{row_data['amount']:.2f}"))
            self.table.setItem(row, 1, QTableWidgetItem(row_data['category']))
            self.table.setItem(row, 2, QTableWidgetItem(row_data['date']))
            total += row_data['amount']
        
        self.total_label.setText(f"Итого за период: {total:.2f}")

    def save_data(self):
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=4)

    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ExpenseTracker()
    window.show()
    sys.exit(app.exec())
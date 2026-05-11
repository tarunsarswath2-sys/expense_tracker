import json
import os
from datetime import date

class ExpenseManager:
    def __init__(self):
        self.data_dir = "data"
        self.data_file = os.path.join(self.data_dir, "expenses.json")
        self._ensure_data_file()

    def _ensure_data_file(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        if not os.path.exists(self.data_file):
            with open(self.data_file, 'w') as f:
                json.dump([], f)

    def _read_data(self):
        with open(self.data_file, 'r') as f:
            return json.load(f)

    def _write_data(self, data):
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=4)

    def add_expense(self, category, amount, expense_date=None):
        data = self._read_data()
        new_id = 1 if not data else max(item['id'] for item in data) + 1
        new_expense = {
            "id": new_id,
            "category": category,
            "amount": float(amount),
            "date": expense_date if expense_date else str(date.today())
        }
        data.append(new_expense)
        self._write_data(data)
        return new_expense

    def get_all_expenses(self):
        return self._read_data()

    def remove_expense(self, expense_id):
        data = self._read_data()
        data = [item for item in data if item['id'] != expense_id]
        self._write_data(data)

    def remove_all_expenses(self):
        self._write_data([])

    def get_grouped_expenses(self):
        data = self._read_data()
        grouped = {}
        for item in data:
            category = item['category']
            amount = item['amount']
            grouped[category] = grouped.get(category, 0) + amount
        return grouped

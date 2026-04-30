import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os

class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.geometry("600x500")

        ttk.Label(root, text="Из:").grid(row=0, column=0, padx=10, pady=10)
        self.from_currency = ttk.Combobox(root, values=[])
        self.from_currency.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(root, text="В:").grid(row=1, column=0, padx=10, pady=10)
        self.to_currency = ttk.Combobox(root, values=[])
        self.to_currency.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(root, text="Сумма:").grid(row=2, column=0, padx=10, pady=10)
        self.amount_entry = ttk.Entry(root)
        self.amount_entry.grid(row=2, column=1, padx=10, pady=10)

        self.convert_button = ttk.Button(root, text="Конвертировать", command=self.convert)
        self.convert_button.grid(row=3, column=0, columnspan=2, pady=10)

        self.history_tree = ttk.Treeview(root, columns=("From", "To", "Amount", "Result"), show="headings")
        self.history_tree.heading("From", text="Из валюты")
        self.history_tree.heading("To", text="В валюту")
        self.history_tree.heading("Amount", text="Сумма")
        self.history_tree.heading("Result", text="Результат")
        self.history_tree.grid(row=4, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        root.grid_rowconfigure(4, weight=1)
        root.grid_columnconfigure(1, weight=1)

        self.load_currencies()
        self.load_history()

    def load_currencies(self):
        try:
            response = requests.get("https://api.exchangerate-api.com/v4/latest/USD")
            data = response.json()
            currencies = list(data["rates"].keys())
            self.from_currency["values"] = currencies
            self.to_currency["values"] = currencies
            self.from_currency.set("USD")
            self.to_currency.set("EUR")
        except Exception:
            messagebox.showerror("Ошибка", "Не удалось загрузить список валют")

    def convert(self):
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом")
                return

            from_curr = self.from_currency.get()
            to_curr = self.to_currency.get()

            if not from_curr or not to_curr:
                messagebox.showerror("Ошибка", "Выберите валюты для конвертации")
                return

            response = requests.get(f"https://api.exchangerate-api.com/v4/latest/{from_curr}")
            data = response.json()

            rate = data["rates"][to_curr]
            result = amount * rate

            self.add_to_history(from_curr, to_curr, amount, result)
            messagebox.showinfo("Результат", f"{amount} {from_curr} = {result:.2f} {to_curr}")

        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму")
        except KeyError:
            messagebox.showerror("Ошибка", "Не удалось получить курс валюты")
        except Exception:
            messagebox.showerror("Ошибка", "Произошла ошибка при конвертации")

    def add_to_history(self, from_curr, to_curr, amount, result):
        self.history_tree.insert("", "end", values=(from_curr, to_curr, f"{amount:.2f}", f"{result:.2f}"))
        self.save_history()

    def save_history(self):
        history = []
        for item in self.history_tree.get_children():
            history.append(self.history_tree.item(item)["values"])
        with open("history.json", "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

    def load_history(self):
        if os.path.exists("history.json"):
            try:
                with open("history.json", "r", encoding="utf-8") as f:
                    history = json.load(f)
                    for record in history:
                        self.history_tree.insert("", "end", values=record)
            except (json.JSONDecodeError, PermissionError):
                messagebox.showwarning("Предупреждение", "Не удалось загрузить историю (файл повреждён или недоступен)")

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
import csv
from expense_manager import ExpenseManager
from chart_manager import ChartManager

class Dashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("Expense Tracker")
        self.geometry("900x650")
        self.configure(bg="#1e1e1e")
        
        self.expense_manager = ExpenseManager()
        
        self._setup_styles()
        self._build_ui()
        self._refresh_data()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("default")
        
        style.configure("TFrame", background="#1e1e1e")
        style.configure("TLabel", background="#1e1e1e", foreground="white", font=("Arial", 10))
        style.configure("Header.TLabel", font=("Arial", 16, "bold"))
        
        # Treeview styling
        style.configure("Treeview", 
                        background="#2b2b2b",
                        foreground="white",
                        fieldbackground="#2b2b2b",
                        rowheight=25)
        style.map('Treeview', background=[('selected', '#4caf50')])
        
        style.configure("Treeview.Heading", 
                        background="#333333", 
                        foreground="white", 
                        font=("Arial", 10, "bold"))

        style.configure("TButton", 
                        font=("Arial", 10, "bold"), 
                        background="#4caf50", 
                        foreground="white",
                        padding=5)
        style.map('TButton', background=[('active', '#45a049')])

    def _build_ui(self):
        # Top Frame for Header and Summary
        top_frame = ttk.Frame(self)
        top_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(top_frame, text="💰 Expense Tracker", style="Header.TLabel").pack(side=tk.LEFT)
        
        # Summary Cards Frame
        self.summary_frame = ttk.Frame(top_frame)
        self.summary_frame.pack(side=tk.RIGHT)
        
        self.lbl_total = ttk.Label(self.summary_frame, text="Total: ₹0", font=("Arial", 10, "bold"))
        self.lbl_total.pack(side=tk.LEFT, padx=10)
        
        self.lbl_categories = ttk.Label(self.summary_frame, text="Categories: 0", font=("Arial", 10, "bold"))
        self.lbl_categories.pack(side=tk.LEFT, padx=10)
        
        self.lbl_highest = ttk.Label(self.summary_frame, text="Highest: None", font=("Arial", 10, "bold"))
        self.lbl_highest.pack(side=tk.LEFT, padx=10)

        # Middle Frame: Form + Chart
        mid_frame = ttk.Frame(self)
        mid_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Form
        form_frame = tk.LabelFrame(mid_frame, text="Add Expense", bg="#1e1e1e", fg="white", font=("Arial", 10, "bold"))
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20), ipadx=10, ipady=10)
        
        ttk.Label(form_frame, text="Category:").grid(row=0, column=0, padx=5, pady=10, sticky=tk.W)
        self.cat_var = tk.StringVar()
        self.entry_cat = ttk.Entry(form_frame, textvariable=self.cat_var)
        self.entry_cat.grid(row=0, column=1, padx=5, pady=10)
        
        ttk.Label(form_frame, text="Amount:").grid(row=1, column=0, padx=5, pady=10, sticky=tk.W)
        self.amt_var = tk.StringVar()
        self.entry_amt = ttk.Entry(form_frame, textvariable=self.amt_var)
        self.entry_amt.grid(row=1, column=1, padx=5, pady=10)
        
        ttk.Label(form_frame, text="Date:").grid(row=2, column=0, padx=5, pady=10, sticky=tk.W)
        self.date_var = tk.StringVar(value=str(date.today()))
        self.entry_date = ttk.Entry(form_frame, textvariable=self.date_var)
        self.entry_date.grid(row=2, column=1, padx=5, pady=10)
        
        add_btn = ttk.Button(form_frame, text="Add Expense", command=self._add_expense)
        add_btn.grid(row=3, column=0, columnspan=2, pady=15)

        # Chart
        chart_container = ttk.Frame(mid_frame)
        chart_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.chart_manager = ChartManager(chart_container)

        # Bottom Frame: Table
        bottom_frame = ttk.Frame(self)
        bottom_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        table_controls = ttk.Frame(bottom_frame)
        table_controls.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(table_controls, text="Recent Expenses", font=("Arial", 12, "bold")).pack(side=tk.LEFT)
        download_csv_btn = ttk.Button(table_controls, text="Download CSV", command=self._download_csv)
        download_csv_btn.pack(side=tk.RIGHT, padx=(5, 0))
        remove_all_btn = ttk.Button(table_controls, text="Remove All", command=self._remove_all_expenses)
        remove_all_btn.pack(side=tk.RIGHT, padx=(5, 0))
        remove_btn = ttk.Button(table_controls, text="Remove Selected", command=self._remove_expense)
        remove_btn.pack(side=tk.RIGHT)

        columns = ("id", "category", "amount", "date")
        self.tree = ttk.Treeview(bottom_frame, columns=columns, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("category", text="Category")
        self.tree.heading("amount", text="Amount")
        self.tree.heading("date", text="Date")
        
        self.tree.column("id", width=50, anchor=tk.CENTER)
        self.tree.column("category", width=150, anchor=tk.W)
        self.tree.column("amount", width=100, anchor=tk.E)
        self.tree.column("date", width=100, anchor=tk.CENTER)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar for tree
        scrollbar = ttk.Scrollbar(self.tree, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _add_expense(self):
        category = self.cat_var.get().strip()
        amount_str = self.amt_var.get().strip()
        expense_date = self.date_var.get().strip()
        
        if not category or not amount_str:
            messagebox.showerror("Error", "Please fill Category and Amount fields")
            return
            
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Amount must be a positive number")
            return
            
        self.expense_manager.add_expense(category, amount, expense_date)
        self.cat_var.set("")
        self.amt_var.set("")
        self.date_var.set(str(date.today()))
        self._refresh_data()

    def _remove_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an expense to remove")
            return
            
        for item in selected:
            item_values = self.tree.item(item, "values")
            expense_id = int(item_values[0])
            self.expense_manager.remove_expense(expense_id)
            
        self._refresh_data()

    def _remove_all_expenses(self):
        if not self.tree.get_children():
            messagebox.showinfo("Info", "There are no expenses to remove")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to remove ALL expenses? This cannot be undone."):
            self.expense_manager.remove_all_expenses()
            self._refresh_data()

    def _download_csv(self):
        expenses = self.expense_manager.get_all_expenses()
        if not expenses:
            messagebox.showinfo("Info", "No expenses to download")
            return
            
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            title="Save Expenses as CSV"
        )
        
        if not filepath:
            return
            
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Category", "Amount", "Date"])
                for exp in expenses:
                    writer.writerow([exp['id'], exp['category'], exp['amount'], exp['date']])
            messagebox.showinfo("Success", f"Data exported successfully to {filepath}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save CSV:\n{e}")

    def _refresh_data(self):
        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        expenses = self.expense_manager.get_all_expenses()
        
        # Update table
        for exp in expenses:
            self.tree.insert("", tk.END, values=(exp["id"], exp["category"], f"₹{exp['amount']:.2f}", exp["date"]))
            
        # Update chart
        grouped = self.expense_manager.get_grouped_expenses()
        self.chart_manager.update_chart(grouped)
        
        # Update summary cards
        total = sum(exp["amount"] for exp in expenses)
        self.lbl_total.config(text=f"Total: ₹{total:.2f}")
        
        self.lbl_categories.config(text=f"Categories: {len(grouped)}")
        
        if grouped:
            highest_cat = max(grouped, key=grouped.get)
            highest_amt = grouped[highest_cat]
            self.lbl_highest.config(text=f"Highest: {highest_cat} (₹{highest_amt:.2f})")
        else:
            self.lbl_highest.config(text="Highest: None")

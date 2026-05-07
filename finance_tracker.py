# personal_finance_tracker.py
from datetime import datetime
import json
import csv
import os
from typing import List, Dict, Optional

# ====================== EXPENSE CLASSES ======================
class Expense:
    def __init__(self, amount: float, category: str, description: str, date: str = None):
        self.date = date or datetime.now().strftime("%Y-%m-%d")
        self.amount = float(amount)
        self.category = category.strip().title()
        self.description = description.strip()

    def to_dict(self) -> Dict:
        return {
            "date": self.date,
            "amount": self.amount,
            "category": self.category,
            "description": self.description
        }

    @classmethod
    def from_dict(cls, data: Dict):
        return cls(
            amount=data["amount"],
            category=data["category"],
            description=data["description"],
            date=data["date"]
        )

    def __str__(self):
        return f"{self.date} | ₹{self.amount:,.2f} | {self.category:12} | {self.description}"


class ExpenseManager:
    def __init__(self):
        self.expenses: List[Expense] = []
        self.budget: Dict[str, float] = {}   # category -> budget

    def add_expense(self, expense: Expense):
        self.expenses.append(expense)

    def get_all_expenses(self) -> List[Expense]:
        return self.expenses

    def search_expenses(self, keyword: str = None, category: str = None, 
                       start_date: str = None, end_date: str = None) -> List[Expense]:
        results = self.expenses
        if keyword:
            keyword = keyword.lower()
            results = [e for e in results if keyword in e.description.lower() or keyword in e.category.lower()]
        if category:
            category = category.strip().title()
            results = [e for e in results if e.category == category]
        if start_date:
            results = [e for e in results if e.date >= start_date]
        if end_date:
            results = [e for e in results if e.date <= end_date]
        return results

    def get_monthly_expenses(self, year: int, month: int) -> List[Expense]:
        return [e for e in self.expenses if e.date.startswith(f"{year}-{month:02d}")]

    def get_category_breakdown(self, expenses: List[Expense] = None) -> Dict[str, float]:
        if expenses is None:
            expenses = self.expenses
        breakdown = {}
        for e in expenses:
            breakdown[e.category] = breakdown.get(e.category, 0) + e.amount
        return breakdown

    def set_budget(self, category: str, amount: float):
        self.budget[category.strip().title()] = float(amount)

    def get_budget_status(self):
        total_budget = sum(self.budget.values())
        total_spent = sum(e.amount for e in self.expenses)
        return {
            "total_budget": total_budget,
            "total_spent": total_spent,
            "remaining": total_budget - total_spent
        }


# ====================== FILE HANDLING ======================
DATA_FILE = "expenses.json"
BACKUP_DIR = "backups"

def ensure_backup_dir():
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)

def save_to_json(manager: ExpenseManager) -> bool:
    ensure_backup_dir()
    data = {
        "expenses": [e.to_dict() for e in manager.expenses],
        "budget": manager.budget
    }
    try:
        # Main data file
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        
        # Backup
        backup_file = f"{BACKUP_DIR}/expenses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving data: {e}")
        return False

def load_from_json(manager: ExpenseManager) -> bool:
    if not os.path.exists(DATA_FILE):
        return False
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        manager.expenses = [Expense.from_dict(e) for e in data.get("expenses", [])]
        manager.budget = data.get("budget", {})
        return True
    except Exception as e:
        print(f"Error loading data: {e}")
        return False

def export_to_csv(expenses: List[Expense], filename: str = None) -> bool:
    if filename is None:
        filename = f"expenses_export_{datetime.now().strftime('%Y%m%d')}.csv"
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Amount", "Category", "Description"])
            for e in expenses:
                writer.writerow([e.date, e.amount, e.category, e.description])
        print(f"✅ Exported successfully to: {filename}")
        return True
    except Exception as e:
        print(f"Error exporting CSV: {e}")
        return False


# ====================== REPORTS ======================
def generate_monthly_report(manager: ExpenseManager, year: int = None, month: int = None):
    if year is None or month is None:
        today = datetime.now()
        year, month = today.year, today.month
    
    monthly_exp = manager.get_monthly_expenses(year, month)
    total = sum(e.amount for e in monthly_exp)
    
    print(f"\n=== MONTHLY REPORT: {year}-{month:02d} ===")
    print(f"Total Expenses     : ₹{total:,.2f}")
    print(f"Transactions       : {len(monthly_exp)}")
    
    breakdown = manager.get_category_breakdown(monthly_exp)
    if breakdown:
        print("\nCategory Breakdown:")
        for cat, amt in sorted(breakdown.items(), key=lambda x: x[1], reverse=True):
            percent = (amt / total * 100) if total > 0 else 0
            print(f"  {cat:15} : ₹{amt:10,.2f}  ({percent:5.1f}%)")
    return total


def view_category_breakdown(manager: ExpenseManager):
    breakdown = manager.get_category_breakdown()
    total = sum(breakdown.values())
    print("\n=== OVERALL CATEGORY BREAKDOWN ===")
    if total == 0:
        print("No expenses recorded yet.")
        return
    for cat, amt in sorted(breakdown.items(), key=lambda x: x[1], reverse=True):
        percent = (amt / total * 100)
        print(f"  {cat:15} : ₹{amt:10,.2f}  ({percent:5.1f}%)")


def view_statistics(manager: ExpenseManager):
    if not manager.expenses:
        print("No expenses recorded yet.")
        return
    
    amounts = [e.amount for e in manager.expenses]
    print("\n=== STATISTICS ===")
    print(f"Total Expenses     : ₹{sum(amounts):,.2f}")
    print(f"Total Entries      : {len(amounts)}")
    print(f"Average Expense    : ₹{sum(amounts)/len(amounts):,.2f}")
    print(f"Highest Expense    : ₹{max(amounts):,.2f}")
    print(f"Lowest Expense     : ₹{min(amounts):,.2f}")


# ====================== MAIN APPLICATION ======================
class FinanceTracker:
    def __init__(self):
        self.manager = ExpenseManager()
        load_from_json(self.manager)  # Load previous data

    def save_data(self):
        save_to_json(self.manager)

    def run(self):
        print("=" * 75)
        print(" " * 20 + "PERSONAL FINANCE TRACKER")
        print("=" * 75)

        while True:
            print("\n" + "=" * 55)
            print(" MAIN MENU")
            print("=" * 55)
            print("1. Add New Expense")
            print("2. View All Expenses")
            print("3. Search Expenses")
            print("4. Generate Monthly Report")
            print("5. View Category Breakdown")
            print("6. Set/Update Budget")
            print("7. Export to CSV")
            print("8. View Statistics")
            print("9. Backup Info")
            print("0. Exit")
            print("=" * 55)

            choice = input("\nEnter your choice (0-9): ").strip()

            if choice == '1':
                self.add_expense()
            elif choice == '2':
                self.view_expenses()
            elif choice == '3':
                self.search_expenses()
            elif choice == '4':
                generate_monthly_report(self.manager)
            elif choice == '5':
                view_category_breakdown(self.manager)
            elif choice == '6':
                self.set_budget()
            elif choice == '7':
                export_to_csv(self.manager.get_all_expenses())
            elif choice == '8':
                view_statistics(self.manager)
            elif choice == '9':
                print(f"\n✅ Backups are automatically created in '{BACKUP_DIR}' folder on every save.")
            elif choice == '0':
                self.save_data()
                print("\n" + "=" * 75)
                print("Thank you for using Personal Finance Tracker!")
                print("All data has been saved successfully.")
                print("=" * 75)
                break
            else:
                print("❌ Invalid choice! Please enter a number between 0-9.")

    def add_expense(self):
        print("\n--- ADD NEW EXPENSE ---")
        try:
            amount = float(input("Enter amount (₹): "))
            if amount <= 0:
                print("❌ Amount must be greater than zero.")
                return
            category = input("Enter category (Food, Rent, Transport, etc.): ")
            description = input("Enter description: ")

            expense = Expense(amount, category, description)
            self.manager.add_expense(expense)
            self.save_data()
            print("✅ Expense added successfully!")
            print(expense)
        except ValueError:
            print("❌ Invalid input! Please enter a valid number for amount.")

    def view_expenses(self):
        print("\n--- ALL EXPENSES ---")
        expenses = self.manager.get_all_expenses()
        if not expenses:
            print("No expenses recorded yet.")
            return
        for i, exp in enumerate(expenses, 1):
            print(f"{i:2d}. {exp}")
        print(f"\nTotal Recorded: ₹{sum(e.amount for e in expenses):,.2f}")

    def search_expenses(self):
        print("\n--- SEARCH EXPENSES ---")
        keyword = input("Keyword (optional): ").strip()
        category = input("Category (optional): ").strip()

        results = self.manager.search_expenses(
            keyword=keyword if keyword else None,
            category=category if category else None
        )

        if not results:
            print("No matching expenses found.")
            return

        print(f"\nFound {len(results)} expense(s):")
        for i, exp in enumerate(results, 1):
            print(f"{i:2d}. {exp}")

    def set_budget(self):
        print("\n--- SET BUDGET ---")
        category = input("Enter category: ").strip()
        try:
            amount = float(input(f"Monthly budget for {category}: ₹"))
            self.manager.set_budget(category, amount)
            self.save_data()
            print(f"✅ Budget for '{category}' set to ₹{amount:,.2f}")
        except ValueError:
            print("❌ Invalid amount entered.")


# ====================== RUN THE PROGRAM ======================
if __name__ == "__main__":
    tracker = FinanceTracker()
    tracker.run()
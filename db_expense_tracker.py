from collections import defaultdict
from db import get_connection
import os
from datetime import date as dt

class Expense_Tracker:
    def __init__(self):
        self.year = ""
        self.month = ""
        self.categories = ["accessories", "beverages", "devices", "essentials", "family & friends", "food", "fruits and nuts", "hospital and medicals", "groceries", "lend", "movies", "outings", "rent", "recharge", "snacks", "studies", "stationary", "travel", "textile", "other"]
    
    def safe_db_operation(self, query, params=None, fetch=False):
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute(query, params or ())

            if fetch:
                result = cur.fetchall()
            else:
                result = None

            conn.commit()
            cur.close()
            conn.close()

            return result

        except Exception as e:
            print("Database error:", e)
            return None
    
    def initialize(self):
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("SELECT current_year, current_month FROM expense_app_settings ORDER BY id DESC LIMIT 1")
            result = cur.fetchone()

            if result:
                self.year, self.month = result
            else:
                print("Enter the timeline for the expense tracker \n\n")
                self.year = input("Enter the year (YYYY) : ")
                self.month = input("Enter the month (MM) : ")

                cur.execute("""
                    INSERT INTO expense_app_settings (current_year, current_month)
                    VALUES (%s, %s)
                """, (self.year, self.month))
                conn.commit()
        except Exception as e:
            print("Error during initialization:", e)
            
    def modify_year(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
    
            self.year = str(input("Enter the year (YYYY) : "))
            self.month = str(input("\nEnter the Month (MM) : "))

            cur.execute("""
                INSERT INTO expense_app_settings (current_year, current_month)
                VALUES (%s, %s)
            """, (self.year, self.month))
            conn.commit()
            cur.close()
            conn.close()
            print("\nYear and month updated successfully.")
        except Exception as e:
            print("Error updating year and month:", e)
            
    def modify_month(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            self.month = str(input("Enter the month (MM) : "))

            cur.execute("""
                UPDATE expense_app_settings
                SET current_month = %s
                ORDER BY id DESC LIMIT 1
            """, (self.month,))
            conn.commit()
            cur.close()
            conn.close()
            print("\nMonth updated successfully.")
        except Exception as e:
            print("Error updating month:", e)

    def add_expense(self, date=None, month=None, year=None):
        conn = get_connection()
        cur = conn.cursor()
        
        if date == None:
            date = input("Enter date (DD) : ")
            
        if year == None:
            year = self.year
        
        if month == None:
            month = self.month
        
        full_date = dt(int(year), int(month), int(date))
        
        print(f"\n\nEnter product name then price of the purchases made on {date}")
        
        product = input("Product name: ")
        while (product not in  ("y", "Y")):
            amount = float(input("Amount (₹): "))

            print("\nSelect Category:")
            for i, cat in enumerate(self.categories, 1):
                print(f"{i}. {cat}")

            cat_choice = int(input("Enter choice: "))
            category = self.categories[cat_choice - 1]

            cur.execute("""
                INSERT INTO expenses (expense_date, product_name, amount, category)
                VALUES (%s, %s, %s, %s)
            """, (full_date, product, amount, category))
            
            product = input("\nall products are entered then press y else enter next product info\n\nproduct name : ")

        conn.commit()
        cur.close()
        conn.close()

        print("Expense added successfully.")
                
    def modify_add_expense(self, expense_id, new_amount):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE expenses
            SET amount = %s
            WHERE id = %s
        """, (new_amount, expense_id))

        conn.commit()
        cur.close()
        conn.close()

    print("Expense updated successfully.")
    
    def modify_entire_day_expense(self, year, month, date):
        conn = get_connection()
        cur = conn.cursor()

        full_date = dt(int(year), int(month), int(date))

        # Delete all entries of that date
        cur.execute("""
            DELETE FROM expenses
            WHERE expense_date = %s
        """, (full_date,))
        
        self.add_expense(date=date, month=month, year=year)

        conn.commit()
        cur.close()
        conn.close()

        print(f"All expenses on {full_date} deleted and new products added successfully.")
        
    def show_products(self, year, month, date):
        print(f"\n\nExpenses on {date}\n\n")
        print(self.expense_dict[year][month][date])
        print(f"Total expenses of {date} = ", self.expense_dict[year][month]["date_totals"][date])
        
    def grant_total(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT SUM(amount) FROM expenses")
        grand_total = cur.fetchone()[0] or 0

        print(f"\n\nGrand Total: ₹{grand_total}\n\n")
        
        cur.close()
        conn.close()
        
    def view_all_expenses(self):
        conn = get_connection()
        cur = conn.cursor()

        # 1️⃣ Grand Total
        cur.execute("SELECT SUM(amount) FROM expenses")
        grand_total = cur.fetchone()[0] or 0

        print("\n========== EXPENSE SUMMARY ==========\n")
        print(f"Grand Total: ₹{grand_total}\n")

        # 2️⃣ Year-wise totals
        cur.execute("""
            SELECT EXTRACT(YEAR FROM expense_date) AS year,
                SUM(amount)
            FROM expenses
            GROUP BY year
            ORDER BY year
        """)

        years = cur.fetchall()

        for year, year_total in years:
            year = int(year)
            print(f"{year} - ₹{year_total}")

            # 3️⃣ Month-wise totals inside this year
            cur.execute("""
                SELECT EXTRACT(MONTH FROM expense_date) AS month,
                    SUM(amount)
                FROM expenses
                WHERE EXTRACT(YEAR FROM expense_date) = %s
                GROUP BY month
                ORDER BY month
            """, (year,))

            months = cur.fetchall()

            for month, month_total in months:
                month = int(month)
                print(f"    Month {month} - ₹{month_total}")

                # 4️⃣ Day-wise totals inside this month
                cur.execute("""
                    SELECT expense_date,
                        SUM(amount)
                    FROM expenses
                    WHERE EXTRACT(YEAR FROM expense_date) = %s
                    AND EXTRACT(MONTH FROM expense_date) = %s
                    GROUP BY expense_date
                    ORDER BY expense_date
                """, (year, month))

                days = cur.fetchall()

                for day, day_total in days:
                    print(f"        {day} - ₹{day_total}")

            print()

        cur.close()
        conn.close()
    
    def date_summary(self, year, month, date):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, product_name, amount, category
            FROM expenses
            WHERE expense_date = %s
        """, (f"{year}-{month}-{date}",))

        rows = cur.fetchall()
        
        print(f"\n----- Expenses for {year}-{month}-{date} -----\n")

        for row in rows:
            print(f"ID: {row[0]} | Product: {row[1]} | ₹{row[2]} | Category: {row[3]}")

        cur.close()
        conn.close()
    
    def monthly_summary(self, year, month):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT SUM(amount)
            FROM expenses
            WHERE EXTRACT(YEAR FROM expense_date) = %s
            AND EXTRACT(MONTH FROM expense_date) = %s
        """, (year, month))

        total = cur.fetchone()[0]

        if total is None:
            total = 0

        print(f"\nTotal for {year} - {month}: ₹{total}")

        cur.close()
        conn.close()
    
    def yearly_summary(self, year):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT EXTRACT(MONTH FROM expense_date) AS month, SUM(amount)
            FROM expenses
            WHERE EXTRACT(YEAR FROM expense_date) = %s
            GROUP BY month
            ORDER BY month
        """, (year,))

        rows = cur.fetchall()
        
        print(f"\n----- Monthly Summary for {year} -----\n")

        for row in rows:
            print(f"Month: {int(row[0])} | Total: ₹{row[1]}")

        cur.close()
        conn.close()
    
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')
        
def main():
    print("\n    Expense Tracker\n\n")
    expense_obj = Expense_Tracker()
    expense_obj.initialize()
    
    user_choice = -1
    
    while user_choice != 6:
        print("\n\n====================================\n")
        print("\n\nCurrent year : ", expense_obj.year)
        print("Current month : ", expense_obj.month)
        print(expense_obj.grant_total())
        print("press 1 : to add expenses of new day")
        print("press 2 : to change month")
        print("press 3 : to change year and month")
        print("press 4 : to view the expenses made")
        print("press 5 : to modify record on particular day")
        print("press 6 : to exit")
        
        user_choice = int(input("\nenter your choice : "))
        
        match user_choice:
            case 1:
                expense_obj.add_expense()
            case 2:
                expense_obj.modify_month()
            case 3:
                expense_obj.modify_year()
            case 4:
                print("\n\npress 1 : to view expenses on particular day")
                print("press 2 : to view expenses of current month")
                print("press 3 : to view expenses of current year")
                print("press 4 : to view of particular month of year")
                print("press 5 : to view expenses of particular year")
                print("press 6 : to view entire transaction history\n\n")
                
                choice = int(input("Enter your choice : "))
                
                match choice:
                    case 1:
                        year = input("Enter year (YYYY) : ")
                        month = input("Enter month (MM) : ")
                        date = input("Enter Date (DD) : ")
                        expense_obj.date_summary(year, month, date)
                    case 2:
                        expense_obj.monthly_summary(expense_obj.year, expense_obj.month)
                    case 3:
                        expense_obj.yearly_summary(expense_obj.year)
                    case 4:
                        year = input("Enter year (YYYY) : ")
                        month = input("Enter month (MM) : ")
                        expense_obj.monthly_summary(year, month)
                    case 5:
                        year = input("Enter year (YYYY) : ")
                        expense_obj.yearly_summary(year)
                    case 6:
                        expense_obj.view_all_expenses()
                    case _ :
                        print("invalid input")
            case 5:
                print("\nEnter year then month then date to modify the product details")
                year = input("Enter the year (YYYY) : ")
                month = input("Enter the month (MM) : ")
                date = input("Enter the date (DD) : ")

                entire_day = int(input(
                    "\npress 1 : to modify the entire day expenses\n"
                    "press 2 : to modify particular product details\n\n"
                    "enter your choice : "
                ))

                if entire_day == 1:
                    expense_obj.modify_entire_day_expense(year, month, date)

                elif entire_day == 2:
                    # Show expenses with IDs
                    conn = get_connection()
                    cur = conn.cursor()

                    full_date = dt(int(year), int(month), int(date))

                    cur.execute("""
                        SELECT id, product_name, amount, category
                        FROM expenses
                        WHERE expense_date = %s
                    """, (full_date,))

                    rows = cur.fetchall()

                    if not rows:
                        print("No expenses found for this date.")
                    else:
                        print("\nExpenses on", full_date)
                        for row in rows:
                            print(f"ID: {row[0]} | Product: {row[1]} | ₹{row[2]} | Category: {row[3]}")

                        expense_id = int(input("\nEnter the ID of the expense to modify: "))
                        new_amount = float(input("Enter the new amount: "))

                        expense_obj.modify_add_expense(expense_id, new_amount)

                        print("Successfully updated.")

                    cur.close()
                    conn.close()

                else:
                    print("Invalid choice.")
                    
            case 6:
                print("programming exiting")
                print("exited")
                
            case _ :
                print("\ngiven input is invalid\nPLease provide a valid input")
    
if __name__ == "__main__":
    main()
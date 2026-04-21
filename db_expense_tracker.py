from collections import defaultdict
from db import get_connection
import os
from datetime import date as dt
from datetime import datetime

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
    
            self.new_year = str(input("Enter the year (YYYY) : "))
            self.new_month = str(input("\nEnter the Month (MM) : "))

            cur.execute("""
                UPDATE expense_app_settings 
                SET current_year = %s, current_month = %s
                WHERE current_year = %s AND current_month = %s
            """, (self.new_year, self.new_month, self.year, self.month))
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
            
            self.new_month = str(input("Enter the month (MM) : "))

            cur.execute("""
                UPDATE expense_app_settings
                SET current_month = %s
                WHERE current_month = %s
            """, (self.new_month, self.month))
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

            category = self.get_category_from_known(cur, product)

            if category:
                print(f"\n Auto-detected category: {category}")
            else:
                print("\n Category not found. Please select the category of the product :")

                for i, cat in enumerate(self.categories, 1):
                    print(f"{i}. {cat}")

                cat_choice = int(input("Enter choice: "))
                category = self.categories[cat_choice - 1]

                # Save to known_categories for future
                cur.execute("""
                    INSERT INTO known_categories (product_name, category)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING
                """, (product, category))

            cur.execute("""
                INSERT INTO expenses (expense_date, product_name, amount, category)
                VALUES (%s, %s, %s, %s)
            """, (full_date, product, amount, category))
            
            product = input("\nall products are entered then press y else enter next product info\n\nproduct name : ")

        conn.commit()
        cur.close()
        conn.close()

        print("Expense added successfully.")
                
    def update_particular_product_expense(self, expense_id, new_amount):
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
    
    def delete_entire_day_expense(self, year, month, date):
        conn = get_connection()
        cur = conn.cursor()

        full_date = dt(int(year), int(month), int(date))

        cur.execute("""
            DELETE FROM expenses
            WHERE expense_date = %s
        """, (full_date,))

        conn.commit()
        cur.close()
        conn.close()

        print(f"All expenses on {full_date} deleted successfully.")
    
    def delete_particular_product_expense(self, expense_id):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM expenses
            WHERE id = %s
        """, (expense_id,))

        conn.commit()
        cur.close()
        conn.close()

        print("Expense deleted successfully.")
    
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
    
    def shift_entire_day_expense(self, year, month, date, new_date):
        conn = get_connection()
        cur = conn.cursor()

        old_full_date = dt(int(year), int(month), int(date))
        new_full_date = dt(int(year), int(month), int(new_date))

        cur.execute("""
            UPDATE expenses
            SET expense_date = %s
            WHERE expense_date = %s
        """, (new_full_date, old_full_date))

        conn.commit()
        cur.close()
        conn.close()

        print(f"All expenses shifted from {old_full_date} to {new_full_date} successfully.")
        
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
    
    def view_all_expenses_with_products(self):
        conn = get_connection()
        cur = conn.cursor()

        # 1️⃣ Grand Total
        cur.execute("SELECT SUM(amount) FROM expenses")
        grand_total = cur.fetchone()[0] or 0

        print("\n========== EXPENSES WITH PRODUCTS ==========\n")
        print(f"Grand Total: ₹{grand_total}\n")

        # 2️⃣ Year totals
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

            # 3️⃣ Month totals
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
                print(f"    Total spent on Month {month} of {year} - ₹{month_total}")

                # 4️⃣ Day totals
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

                    # 5️⃣ Products inside that day
                    cur.execute("""
                        SELECT product_name, amount
                        FROM expenses
                        WHERE expense_date = %s
                        ORDER BY product_name
                    """, (day,))

                    products = cur.fetchall()

                    for product, amount in products:
                        print(f"            {product} - ₹{amount}")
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
        
        #find the total amount spent on that day
        cur.execute("""
            SELECT SUM(amount)
            FROM expenses
            WHERE expense_date = %s
        """, (f"{year}-{month}-{date}",))

        day_total = cur.fetchone()[0] or 0
        print(f"\nTotal expenses : ₹{day_total}")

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
    
    def monthly_summary_with_product_details(self, year, month):
        conn = get_connection()
        cur = conn.cursor()

        # Month total
        cur.execute("""
            SELECT SUM(amount)
            FROM expenses
            WHERE EXTRACT(YEAR FROM expense_date) = %s
            AND EXTRACT(MONTH FROM expense_date) = %s
        """, (year, month))

        month_total = cur.fetchone()[0] or 0

        print(f"\n========== {year}-{month} EXPENSE SUMMARY ==========\n")
        print(f"Month Total of {year}-{month} : ₹{month_total}\n")

        # Day totals
        cur.execute("""
            SELECT expense_date, SUM(amount)
            FROM expenses
            WHERE EXTRACT(YEAR FROM expense_date) = %s
            AND EXTRACT(MONTH FROM expense_date) = %s
            GROUP BY expense_date
            ORDER BY expense_date
        """, (year, month))

        days = cur.fetchall()

        for day, day_total in days:
            print(f"{day} - ₹{day_total}")

            # Products inside that day
            cur.execute("""
                SELECT product_name, amount
                FROM expenses
                WHERE expense_date = %s
                ORDER BY product_name
            """, (day,))

            products = cur.fetchall()

            for product, amount in products:
                print(f"    {product} - ₹{amount}")
        
        print(f"\n\nMonth Total of {year}-{month} : ₹{month_total}\n")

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
    
    def yearly_summary_with_product_details(self, year):
        conn = get_connection()
        cur = conn.cursor()

        # Year total
        cur.execute("""
            SELECT SUM(amount)
            FROM expenses
            WHERE EXTRACT(YEAR FROM expense_date) = %s
        """, (year,))

        year_total = cur.fetchone()[0] or 0

        print(f"\n========== {year} EXPENSE SUMMARY ==========\n")
        print(f"Year Total: ₹{year_total}\n")

        # Month totals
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
            print(f"Total spent on Month {month} of {year} - ₹{month_total}")

            # Day totals
            cur.execute("""
                SELECT expense_date, SUM(amount)
                FROM expenses
                WHERE EXTRACT(YEAR FROM expense_date) = %s
                AND EXTRACT(MONTH FROM expense_date) = %s
                GROUP BY expense_date
                ORDER BY expense_date
            """, (year, month))

            days = cur.fetchall()

            for day, day_total in days:
                print(f"    {day} - ₹{day_total}")

                # Products inside that day
                cur.execute("""
                    SELECT product_name, amount
                    FROM expenses
                    WHERE expense_date = %s
                    ORDER BY product_name
                """, (day,))

                products = cur.fetchall()

                for product, amount in products:
                    print(f"        {product} - ₹{amount}")

            print()

        cur.close()
        conn.close()
    
    def expense_product_analyzer(self, start_date, end_date, products):
        conn = get_connection()
        cur = conn.cursor()
        
        cur.execute("""
                    SELECT expense_date, product_name, amount
                    FROM expenses
                    WHERE expense_date BETWEEN %s AND %s
                    AND product_name = ANY(%s)
                    ORDER BY expense_date
                    """, (start_date, end_date, products))
        
        rows = cur.fetchall()
        
            # Calculate total
        total_amount = sum(row[2] for row in rows)

        # Format dates for display
        start_fmt = datetime.strptime(start_date, "%Y-%m-%d").strftime("%d-%m-%Y")
        end_fmt = datetime.strptime(end_date, "%Y-%m-%d").strftime("%d-%m-%Y")

        print(f"\nExpense analysis on given products from {start_fmt} to {end_fmt}\n")
        print(f"total expense spent : ₹{total_amount}\n")

        current_date = None

        for expense_date, product, amount in rows:

            date_str = expense_date.strftime("%d-%m-%Y")

            if current_date != date_str:
                print(date_str)
                current_date = date_str

            print(f"        {product} - ₹{amount}")

        cur.close()
        conn.close()
    
    def expense_category_analyzer(self, start_date, end_date, categories):
        conn = get_connection()
        cur = conn.cursor()
        
        cur.execute("""
                    SELECT expense_date, category, amount
                    FROM expenses
                    WHERE expense_date BETWEEN %s AND %s
                    AND category = ANY(%s)
                    ORDER BY expense_date
                    """, (start_date, end_date, categories))
        
        rows = cur.fetchall()
        
            # Calculate total
        total_amount = sum(row[2] for row in rows)

        # Format dates for display
        start_fmt = datetime.strptime(start_date, "%Y-%m-%d").strftime("%d-%m-%Y")
        end_fmt = datetime.strptime(end_date, "%Y-%m-%d").strftime("%d-%m-%Y")

        print(f"\nExpense analysis on given categories from {start_fmt} to {end_fmt}\n")
        print(f"total expense spent : ₹{total_amount}\n")

        current_date = None

        for expense_date, category, amount in rows:

            date_str = expense_date.strftime("%d-%m-%Y")

            if current_date != date_str:
                print(date_str)
                current_date = date_str

            print(f"        {category} - ₹{amount}")

        cur.close()
        conn.close()
    
    def get_category_from_known(self, cur, product):
        # Step 1: exact match
        cur.execute("""
            SELECT category FROM known_categories
            WHERE product_name = %s
            LIMIT 1
        """, (product,))
        
        result = cur.fetchone()
        if result:
            return result[0]

        # Step 2: word-by-word match
        words = product.split()

        for word in words:
            cur.execute("""
                SELECT category FROM known_categories
                WHERE product_name = %s
                LIMIT 1
            """, (word,))
            
            result = cur.fetchone()
            if result:
                return result[0]

        return None
        
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')
        
def main():
    print("\n    Expense Tracker\n\n")
    expense_obj = Expense_Tracker()
    user_choice = -1
    
    while user_choice != 6:
        expense_obj.initialize()
        print("\n\n====================================\n")
        print("\n\nCurrent year : ", expense_obj.year)
        print("Current month : ", expense_obj.month)
        print(expense_obj.grant_total())
        print("press 1 : to add expenses of new day")
        print("press 2 : to change month")
        print("press 3 : to change year and month")
        print("press 4 : to view the expenses made on this month")
        print("press 5 : expense analysis based on products and categories")
        print("press 6 : to view the expenses chart")
        print("press 7 : to modify record on particular day")
        print("press 8 : to exit")

        user_choice = int(input("\nenter your choice : "))
        
        match user_choice:
            case 1:
                expense_obj.add_expense()
            case 2:
                expense_obj.modify_month()
            case 3:
                expense_obj.modify_year()
            case 4:
                expense_obj.monthly_summary_with_product_details(expense_obj.year, expense_obj.month)
            case 5:
                print("\n\nSelect Timeline for the expenses analysis\n\n")
                print("press 1 : From date (YYYY-MM-DD) to date (YYYY-MM-DD)")
                print("press 2 : from month of year (YYYY-MM) to month of year (YYYY-MM)")
                timeline = int(input("\nEnter your choice : "))
                
                match timeline:
                    case 1:
                        start_date = input("Enter start date (YYYY-MM-DD) : ")
                        end_date = input("Enter end date (YYYY-MM-DD) : ")
                    case 2:
                        start_month = input("Enter start month (YYYY-MM) : ")
                        end_month = input("Enter end month (YYYY-MM) : ")
                        
                        start_date = start_month+"-01" 
                        
                        if end_month.split("-")[1] in ("01", "03", "05", "07", "08", "10", "12"):
                            end_date = end_month+"-31"
                        if end_month.split("-")[1] in ("04", "06", "09", "11"):
                            end_date = end_month+"-30"
                        if end_month.split("-")[1] == "02":
                            year = int(end_month.split("-")[0])
                            if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
                                end_date = end_month+"-29"
                            else:
                                end_date = end_month+"-28"

                print("\n\nSelect the requirement for the expenses analysis\n\n")
                print("press 3 : Based on PRODUCT NAME")
                print("press 4 : Based on CATEGORIES")
                        
                requirement = int(input("\nEnter your choice : "))
                        
                match requirement:
                    case 3:
                        products = []
                        prod = input("Enter the first product name : ")
                        products.append(prod)
                        while prod.lower() != "y":
                            prod = input("Enter another product name (or y to finish) : ")
                            products.append(prod)
                        expense_obj.expense_product_analyzer(start_date, end_date, products)
                        
                    case 4:
                        categories = []
                        cat = input("Enter the first category name : ")
                        categories.append(cat)
                        while cat.lower() != "y":
                            cat = input("Enter another category name (or y to finish) : ")
                            categories.append(cat)   
                        expense_obj.expense_category_analyzer(start_date, end_date, categories)            
                
            case 6:
                print("\n\n To view expenses of\n\n")
                print("press 1  : particular day")
                print("press 2  : current month")
                print("press 3  : current month with product details")
                print("press 4  : current year")
                print("press 5  : current year with product details")
                print("press 6  : particular month of year")
                print("press 7  : particular month of year with product details")
                print("press 8  : particular year")
                print("press 9  : particular year with product details")
                print("press 10 : entire transaction history")
                print("press 11 : entire transaction history with product details")
                print("press 12 : to exit\n")
                print("Note : for particular month and year details you will be asked to enter the month and year respectively\n\n")

                choice = int(input("Enter your choice : "))
                
                match choice:
                    case 1:
                        year = input("Enter year (YYYY) : ")
                        month = input("Enter month (MM) : ")
                        date = input("Enter Date (DD)   : ")
                        expense_obj.date_summary(year, month, date)
                    case 2:
                        expense_obj.monthly_summary(expense_obj.year, expense_obj.month)
                    case 3:
                        expense_obj.monthly_summary_with_product_details(expense_obj.year, expense_obj.month)
                    case 4:
                        expense_obj.yearly_summary(expense_obj.year)
                    case 5:
                        expense_obj.yearly_summary_with_product_details(expense_obj.year)
                    case 6:
                        year = input("Enter year (YYYY) : ")
                        month = input("Enter month (MM) : ")
                        expense_obj.monthly_summary(year, month)
                    case 7:
                        year = input("Enter year (YYYY) : ")
                        month = input("Enter month (MM) : ")
                        expense_obj.monthly_summary_with_product_details(year, month)
                    case 8:
                        year = input("Enter year (YYYY) : ")
                        expense_obj.yearly_summary(year)
                    case 9:
                        year = input("Enter year (YYYY) : ")
                        expense_obj.yearly_summary_with_product_details(year)
                    case 10:
                        expense_obj.view_all_expenses()
                    case 11:
                        expense_obj.view_all_expenses_with_products()
                    case 12:
                        continue
                    case _ :
                        print("invalid input")
            
            case 7:
                print("\nEnter year then month then date to modify the product details")
                year = input("Enter the year (YYYY) : ")
                month = input("Enter the month (MM) : ")
                date = input("Enter the date (DD)   : ")

                entire_day = int(input(
                    "\npress 1 : to update particular product details \n"
                    "press 2 : to delete particular product details\n"
                    "press 3 : to delete entire day expenses\n"
                    "press 4 : to shift the expenses of that day to another day\n"
                    "press 5 : to modify the entire day expenses\n"
                    "press 6 : to exit\n\n"
                    "enter your choice : "
                ))
                
                match entire_day:
                    case 1:
                        expense_obj.date_summary(year, month, date)
                        expense_id = int(input("\nEnter the ID of the expense to modify: "))
                        new_amount = float(input("\nEnter the new amount: "))
                        expense_obj.update_particular_product_expense(expense_id, new_amount)

                    case 2:
                        expense_obj.date_summary(year, month, date)
                        expense_id = int(input("\nEnter the ID of the expense to modify: "))
                        expense_obj.delete_particular_product_expense(expense_id)
                    
                    case 3:
                        expense_obj.delete_entire_day_expense(year, month, date)
                        
                    case 4:
                        new_date = input("\nEnter the new date to shift the expenses (DD) : ")
                        expense_obj.shift_entire_day_expense(year, month, date, new_date)
                        
                    case 5:
                        expense_obj.modify_entire_day_expense(year, month, date)
                        
                    case 6:
                        continue

                    case _ :
                        print("Invalid choice.")
                    
            case 8:
                print("programming exiting")
                print("exited")
                
            case _ :
                print("\ngiven input is invalid\nPLease provide a valid input")
    
if __name__ == "__main__":
    main()
from collections import defaultdict
class Expense_Tracker:
    def __init__(self):
        self.expense_dict = {}
        self.grand_total = 0
        self.year_totals = defaultdict(int)
        self.year = ""
        self.month = ""
        self.categories = ["food", "snacks", "beverages", "travel", "rent", "movies", "accessories", "devices", "recharge", "textile", "essentials", "studies", "lend", "outings", "other"]
    
    def initialize(self):
        if self.year == "":
            self.year = str(input("Enter the year : "))
        
        if self.month == "":
            self.month = str(input("\nEnter the Month : "))
            
        if not self.year in self.expense_dict:
            self.expense_dict[self.year] = {"month_totals":defaultdict(int)}
        
        if not self.month in self.expense_dict[self.year]:
            self.expense_dict[self.year][self.month] = {"date_totals":defaultdict(int)}
            
    def modify_year(self):
        self.year = str(input("Enter the year : "))
        self.month = str(input("\nEnter the Month : "))
        
        if not self.year in self.expense_dict:
            self.expense_dict[self.year] = {"month_totals":defaultdict(int)}
        
        if not self.month in self.expense_dict[self.year]:
            self.expense_dict[self.year][self.month] = {"date_totals":defaultdict(int)}
    def modify_month(self):
        self.month = str(input("\nEnter the Month : "))
        
        if not self.month in self.expense_dict[self.year]:
            self.expense_dict[self.year][self.month] = {"date_totals":defaultdict(int)}
    
    def display(self, Year=None, Month=None, Date=None):
        
        #expenses made on particular year
        if Year != None and Month == None and Date == None:
            if Year in self.expense_dict:
                print(f"\n===== YEAR : {Year} =====")

                print("\nMonth Totals:")
                for month, total in self.expense_dict[Year]["month_totals"].items():
                    print(f"{month} : ₹{total}")

                for month, month_data in self.expense_dict[Year].items():
                    if month == "month_totals":
                        continue

                    print(f"\n--- {month} ---")
                    for date, products in month_data.items():
                        if date == "date_totals":
                            continue

                        print(f"\nDate: {date}")
                        for product, price in products.items():
                            print(f"  {product} : ₹{price}")

                        print("  Total:", month_data["date_totals"][date])

                print("\nYear Totals:", dict(self.year_totals))
                print("Grand Total:", self.grand_total)
            else:
                print(f"\nNo expenses recorded for the year {Year}.")
        
        #expenses made on particular month of a year
        elif Year != None and Month != None and Date == None:
            if Year in self.expense_dict and Month in self.expense_dict[Year]:
                print(f"\n===== YEAR : {Year} =====")
                print(f"\n--- {Month} ---")
                for date, products in self.expense_dict[Year][Month].items():
                    if date == "date_totals":
                        continue

                    print(f"\nDate: {date}")
                    for product, price in products.items():
                        print(f"  {product} : ₹{price}")

                    print("  Total:", self.expense_dict[Year][Month]["date_totals"][date])
            else:
                print(f"\nNo expenses recorded for the month {Month} in the year {Year}.")
        
        #expenses made on particular date of a month of a year
        elif Year != None and Month != None and Date != None:
            if Year in self.expense_dict and Month in self.expense_dict[Year] and Date in self.expense_dict[Year][Month]:
                print(f"\n===== YEAR : {Year} =====")
                print(f"\n--- {Month} ---")
                print(f"\nDate: {Date}")
                for product, price in self.expense_dict[Year][Month][Date].items():
                    print(f"  {product} : ₹{price}")

                print("  Total:", self.expense_dict[Year][Month]["date_totals"][Date])
            else:
                print(f"\nNo expenses recorded for the date {Date} in the month {Month} of the year {Year}.")
        
        #entire transaction history
        elif Year == None and Month == None and Date == None:
            for year, year_data in self.expense_dict.items():
                print(f"\n===== YEAR : {year} =====")

                print("\nMonth Totals:")
                for month, total in year_data["month_totals"].items():
                    print(f"{month} : ₹{total}")

                for month, month_data in year_data.items():
                    if month == "month_totals":
                        continue

                    print(f"\n--- {month} ---")
                    for date, products in month_data.items():
                        if date == "date_totals":
                            continue

                        print(f"\nDate: {date}")
                        for product, price in products.items():
                            print(f"  {product} : ₹{price}")

                        print("  Total:", month_data["date_totals"][date])

            print("\nYear Totals:", dict(self.year_totals))
            print("Grand Total:", self.grand_total)
            
    def add_day_expense(self):
        present = True
        
        while present == True:
            date = str(input("\nEnter date : "))
            if date in self.expense_dict[self.year][self.month]:
                print("date already present")
            else:
                present = False
            
        self.expense_dict[self.year][self.month][date] = {}
        
        print(f"\n\nEnter product name then price of the purchases made on {date}")
        
        product_name = str(input("\n\nProduct name : "))
        while (product_name not in  ("y", "Y")):
            product_price = str(input("Price (Rs ₹) : "))
            if product_name not in self.expense_dict[self.year][self.month][date]:
                self.expense_dict[self.year][self.month][date][product_name] = int(product_price)  
            else:
                self.expense_dict[self.year][self.month][date][product_name] += int(product_price)
            product_name = input("\nall products are entered then press y else enter next product info\n\nproduct name : ")
        self.calculate_total_day(date)
        print(f"Total expenses of {date} = ", self.expense_dict[self.year][self.month]["date_totals"][date])
    
    def calculate_total_day(self, date, month=None, year=None):
        if month == None:
            month = self.month
        
        if year == None:
            year = self.year
            
        self.expense_dict[year][month]["date_totals"][date] = 0
        for i in self.expense_dict[year][month][date].values():
            self.expense_dict[year][month]["date_totals"][date] += i
        
        self.expense_dict[year]["month_totals"][month] +=  self.expense_dict[year][month]["date_totals"][date]
        self.year_totals[year] += self.expense_dict[year][month]["date_totals"][date]
        self.grand_total += self.expense_dict[year][month]["date_totals"][date]
    
    def re_calculate(self, type, date="None", month="None", year="None"):
        if type == "date":
            self.expense_dict[year][month]["date_totals"][date]  = 0
            for i in self.expense_dict[year][month][date].values():
                self.expense_dict[year][month]["date_totals"][date] += i
            self.re_calculate(type = "month", month=month, year=year)
            
        elif type == "month":
            self.expense_dict[year]["month_totals"][month] = 0
            for i in self.expense_dict[year][month]['date_totals'].values():
                self.expense_dict[year]["month_totals"][month] += i
            self.re_calculate(type = "year", year=year)
                            
        elif type == 'year':
            self.year_totals[year] = 0
            for i in self.expense_dict[year]['month_totals'].values():
                self.year_totals[year] += i 
            self.re_calculate(type = "grand")               
                
        elif type == "grand":
            self.grand_total = 0
            for i in self.year_totals.values():
                self.grand_total += i
                
    def modify_add_expense(self, p_name, new_price, date, month, year):
        cur_price = self.expense_dict[year][month][date][p_name]
        diff = new_price - cur_price
        self.expense_dict[year][month][date][p_name] = new_price
        self.expense_dict[year][month]['date_totals'][date] += diff
        self.expense_dict[year]["month_totals"][month] += diff
        self.year_totals[year] += diff
        self.grand_total += diff
    
    def modify_entire_day_expense(self, date, month, year):
        cur_total = self.expense_dict[year][month]["date_totals"][date]
        
        self.expense_dict[year][month]["date_totals"][date] = 0
        self.expense_dict[year]["month_totals"][month] -= cur_total
        self.year_totals[year] -= cur_total
        self.grand_total -= cur_total        
        
        self.expense_dict[year][month][date] = {}
        
        print(f"\n\nEnter product name then price of the purchases made on {date}")
        
        product_name = str(input("\n\nProduct name : "))
        while (product_name not in  ("y", "Y")):
            product_price = str(input("Price (Rs ₹) : "))
            if product_name not in self.expense_dict[year][month][date]:
                self.expense_dict[year][month][date][product_name] = int(product_price)  
            else:
                self.expense_dict[year][month][date][product_name] += int(product_price)
            product_name = input("\nall products are entered then press y else enter next product info\n\nproduct name : ")
        self.calculate_total_day(date, month, year)
        self.show_products(year, month, date)
        
    
    def show_products(self, year, month, date):
        print(f"\n\nExpenses on {date}\n\n")
        print(self.expense_dict[year][month][date])
        print(f"Total expenses of {date} = ", self.expense_dict[year][month]["date_totals"][date])
            
def main():
    print("\n    Expense Tracker\n\n")
    expense_obj = Expense_Tracker()
    expense_obj.initialize()
    
    user_choice = -1
    
    while user_choice != 6:
        print("\n\nCurrent year : ", expense_obj.year)
        print("Current month : ", expense_obj.month)
        print("\n\npress 1 : to add expenses of new day")
        print("press 2 : to change month")
        print("press 3 : to change year and month")
        print("press 4 : to view the expenses made")
        print("press 5 : to modify record on particular day")
        print("press 6 : to exit")
        
        user_choice = int(input("\nenter your choice : "))
        
        match user_choice:
            case 1:
                expense_obj.add_day_expense()
            case 2:
                expense_obj.modify_month()
            case 3:
                expense_obj.modify_year()
            case 4:
                range = int(input(""""
                                  \n\npress 1 : to view expenses on particular day\n
                                  press 2 : to view expenses of current month\n
                                  press 3 : to view expenses of current year\n
                                  press 4 : to view of particular month of year\n
                                  press 5 : to view expenses of particular year\n
                                  Press 6 : To view entire transaction history\n\nenter your choice : 
                                  """))
                choice = int(input("\n\nEnter your choice : "))
                
                match choice:
                    case 1:
                        year = input("Enter year : ")
                        month = input("Enter month : ")
                        day = input("Enter Date : ")
                        expense_obj.display(year, month, date)
                    case 2:
                        expense_obj.display(year=expense_obj.year, month=expense_obj.month)
                    case 3:
                        expense_obj.display(year=expense_obj.year)
                    case 4:
                        year = input("Enter year : ")
                        month = input("Enter month : ")
                        expense_obj.display(year=year, month=month)
                    case 5:
                        year = input("Enter year : ")
                        expense_obj.display(year=year)
                    case 6:
                        expense_obj.display()
                    case _ :
                        print("invalid input")
            case 5:
                print("\nEnter year then month then date to modify the product details")
                year = input("\nEnter the year : ")
                month = input("Enter the month : ")
                date = input("Enter the date")
                
                entire_day = int(input("\npress 1 : to modify the entire day expenses\npress 2 : to modify particular product details\n\nenter your choice : "))
            
                if entire_day == 1:
                    expense_obj.modify_entire_day_expense(date, month, year)
                
                else:
                    expense_obj.show_products(year, month, date)
                    
                    p_name = input("enter the product name to change : ")
                    p_price = int(input("enter the new price : "))
                    
                    expense_obj.modify_add_expense(p_name, p_price, date, month, year)
                    
                    print("successfully changed the details and updated the total")
                    
                    expense_obj.show_products(year, month, date)
                    
            case 6:
                print("programming exiting")
                print("exited")
                
            case _ :
                print("\ngiven input is invalid\PLease provide a valid input")
                
    
if __name__ == "__main__":
    main()
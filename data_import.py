import re
from datetime import date
from db import get_connection


CATEGORIES = [
    "accessories", "beverages", "devices", "essentials",
    "family & friends", "food", "fruits and nuts",
    "hospital and medicals", "groceries", "lend",
    "movies", "outings", "rent", "recharge",
    "snacks", "studies", "stationary", "travel",
    "textile", "other"
]


def infer_category(product):
    p = product.lower().strip()

    # TRAVEL
    if any(x in p for x in ["bus", "train", "auto", "travel", "flight", "airport", "ticket"]):
        return "travel"

    # MOVIES
    if "movie" in p:
        return "movies"

    # RECHARGE / FAMILY
    if "recharge" in p:
        if any(x in p for x in ["appa", "amma", "patti", "friends"]):
            return "family & friends"
        return "recharge"

    # FOOD
    if any(x in p for x in [
        "breakfast", "lunch", "dinner", "burger", "pizza",
        "briyani", "uttapam", "idly", "idli"
    ]):
        return "food"

    # SNACKS
    if any(x in p for x in [
        "egg", "omlette", "bajji", "samosa", "snickers",
        "waffle", "ice cream", "popcorn", "chips",
        "peanut", "sweet", "cake", "corn"
    ]):
        return "snacks"

    # BEVERAGES
    if any(x in p for x in [
        "tea", "coffee", "hot chocolate",
        "hot nutella", "sugarcane", "badam milk",
        "cold coffee", "juice", "amul"
    ]):
        return "beverages"

    # FRUITS
    if "fruit" in p or "dates" in p:
        return "fruits and nuts"

    # ESSENTIALS
    if any(x in p for x in ["haircut", "soap"]):
        return "essentials"

    # STUDIES
    if "nptel" in p:
        return "studies"

    # OUTINGS
    if any(x in p for x in ["zoo", "play", "museum"]):
        return "outings"

    # DEVICES
    if any(x in p for x in ["laptop", "drawer"]):
        return "devices"

    # ACCESSORIES
    if "tempered glass" in p or "phone case" in p:
        return "accessories"

    # TEXTILE
    if any(x in p for x in ["shirt", "cloth"]):
        return "textile"

    return "other"


def import_data():
    conn = get_connection()
    cur = conn.cursor()

    current_date = None

    with open("expense_raw.txt", "r", encoding="utf-8") as file:
        lines = file.readlines()

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # Match date line: 8/1/26 (831)
        date_match = re.match(r"(\d{1,2})/(\d{1,2})/(\d{2})", line)
        if date_match:
            day = int(date_match.group(1))
            month = int(date_match.group(2))
            year = 2000 + int(date_match.group(3))
            current_date = date(year, month, day)
            continue

        # Match expense line: Coffee - 20
        if "-" in line and current_date:
            parts = line.rsplit("-", 1)

            product = parts[0].strip()
            amount_part = parts[1].strip()

            # Extract numeric value safely
            amount_match = re.findall(r"\d+\.?\d*", amount_part)
            if not amount_match:
                continue

            amount = float(amount_match[0])
            category = infer_category(product)

            cur.execute("""
                INSERT INTO expenses (expense_date, product_name, amount, category)
                VALUES (%s, %s, %s, %s)
            """, (current_date, product, amount, category))

    conn.commit()
    cur.close()
    conn.close()

    print("✅ All raw expenses imported successfully.")


if __name__ == "__main__":
    import_data()
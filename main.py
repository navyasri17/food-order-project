import sqlite3  
import random  

# ---------------- Database Setup ----------------  
def create_tables():  
    conn = sqlite3.connect("food_ordering.db")  
    cur = conn.cursor()  

    # Users table  
    cur.execute("""CREATE TABLE IF NOT EXISTS users (  
                    id INTEGER PRIMARY KEY AUTOINCREMENT,  
                    username TEXT UNIQUE,  
                    password TEXT)""")  

    # Food Menu table  
    cur.execute("""CREATE TABLE IF NOT EXISTS food (  
                    id INTEGER PRIMARY KEY AUTOINCREMENT,  
                    name TEXT,  
                    price REAL,  
                    stock INTEGER)""")  

    # Orders table  
    cur.execute("""CREATE TABLE IF NOT EXISTS orders (  
                    id INTEGER PRIMARY KEY AUTOINCREMENT,  
                    user_id INTEGER,  
                    food_id INTEGER,  
                    quantity INTEGER,  
                    total_price REAL,  
                    status TEXT,  
                    FOREIGN KEY(user_id) REFERENCES users(id),  
                    FOREIGN KEY(food_id) REFERENCES food(id))""")  

    conn.commit()  
    conn.close()  

# ---------------- User Functions ----------------  
def register_user(username, password):  
    conn = sqlite3.connect("food_ordering.db")  
    cur = conn.cursor()  
    try:  
        cur.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))  
        conn.commit()  
        print("✅ Registration successful!")  
    except sqlite3.IntegrityError:  
        print("⚠ Username already exists.")  
    conn.close()  

def login_user(username, password):  
    conn = sqlite3.connect("food_ordering.db")  
    cur = conn.cursor()  
    cur.execute("SELECT id FROM users WHERE username=? AND password=?", (username, password))  
    user = cur.fetchone()  
    conn.close()  
    return user[0] if user else None  

# ---------------- Food Menu Functions ----------------  
def add_food(name, price, stock):  
    conn = sqlite3.connect("food_ordering.db")  
    cur = conn.cursor()  
    cur.execute("INSERT INTO food (name, price, stock) VALUES (?, ?, ?)", (name, price, stock))  
    conn.commit()  
    conn.close()  

def view_food():  
    conn = sqlite3.connect("food_ordering.db")  
    cur = conn.cursor()  
    cur.execute("SELECT * FROM food")  
    items = cur.fetchall()  
    conn.close()  

    if items:  
        print("\n--- Available Food Menu ---")  
        for row in items:  
            print(f"ID: {row[0]} | {row[1]} | ₹{row[2]} | Stock: {row[3]}")  
    else:  
        print("⚠ No food items available.")  

def search_food(keyword=None, min_price=None, max_price=None):  
    conn = sqlite3.connect("food_ordering.db")  
    cur = conn.cursor()  

    query = "SELECT * FROM food WHERE 1=1"  
    params = []  

    if keyword:  
        query += " AND name LIKE ?"  
        params.append(f"%{keyword}%")  

    if min_price is not None:  
        query += " AND price >= ?"  
        params.append(min_price)  

    if max_price is not None:  
        query += " AND price <= ?"  
        params.append(max_price)  

    cur.execute(query, params)  
    results = cur.fetchall()  
    conn.close()  

    if results:  
        print("\n--- Search Results ---")  
        for row in results:  
            print(f"ID: {row[0]} | {row[1]} | ₹{row[2]} | Stock: {row[3]}")  
    else:  
        print("⚠ No food items match your search.")  

# ---------------- Order Functions ----------------  
def place_order(user_id, food_id, quantity):  
    conn = sqlite3.connect("food_ordering.db")  
    cur = conn.cursor()  

    # Check stock  
    cur.execute("SELECT stock, price FROM food WHERE id=?", (food_id,))  
    item = cur.fetchone()  

    if item and item[0] >= quantity:  
        total_price = item[1] * quantity  

        # Reduce stock  
        cur.execute("UPDATE food SET stock = stock - ? WHERE id=?", (quantity, food_id))  

        # Save order with initial status  
        cur.execute("INSERT INTO orders (user_id, food_id, quantity, total_price, status) VALUES (?, ?, ?, ?, ?)",  
                    (user_id, food_id, quantity, total_price, "Ordered"))  

        conn.commit()  
        print(f"✅ Order placed successfully! Total = ₹{total_price}")  
    else:  
        print("⚠ Not enough stock available.")  

    conn.close()  

def update_order_status():  
    statuses = ["Ordered", "Preparing", "Out for Delivery", "Delivered"]  
    return random.choice(statuses)  

def view_order_history(user_id):  
    conn = sqlite3.connect("food_ordering.db")  
    cur = conn.cursor()  
    cur.execute("""SELECT o.id, f.name, o.quantity, o.total_price, o.status  
                   FROM orders o  
                   JOIN food f ON o.food_id = f.id  
                   WHERE o.user_id=?""", (user_id,))  
    orders = cur.fetchall()  
    conn.close()  

    if orders:  
        print("\n--- Your Order History ---")  
        for order in orders:  
            current_status = update_order_status()  
            print(f"Order ID: {order[0]} | Item: {order[1]} | Qty: {order[2]} | Total: ₹{order[3]} | Status: {current_status}")  
    else:  
        print("⚠ No orders found.")  

# ---------------- Main Program ----------------  
def main():  
    create_tables()  

    # Add sample food items only if table is empty
    conn = sqlite3.connect("food_ordering.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM food")
    count = cur.fetchone()[0]
    conn.close()

    if count == 0:
        add_food("Pizza", 150, 10)
        add_food("Burger", 80, 15)
        add_food("Biryani", 200, 8)
        add_food("Pasta", 120, 12)
        add_food("Sandwich", 70, 20)
        add_food("Fried Rice", 130, 10)
        add_food("Chicken Wings", 180, 5)
        add_food("Ice Cream", 50, 25)

    print("=== Welcome to Python Food Ordering System ===")  
    user_id = None  

    while True:  
        if not user_id:  
            print("\n1. Register\n2. Login\n3. Exit")  
            choice = input("Enter choice: ")  

            if choice == "1":  
                u = input("Username: ")  
                p = input("Password: ")  
                register_user(u, p)  

            elif choice == "2":  
                u = input("Username: ")  
                p = input("Password: ")  
                user_id = login_user(u, p)  
                if user_id:  
                    print("✅ Login successful!")  
                else:  
                    print("⚠ Invalid credentials.")  

            elif choice == "3":  
                break  

        else:  
            print("\n1. View Food Menu\n2. Search Food\n3. Place Order\n4. Order History\n5. Logout")  
            choice = input("Enter choice: ")  

            if choice == "1":  
                view_food()  

            elif choice == "2":  
                keyword = input("Enter keyword (leave blank if not needed): ").strip()  
                min_price = input("Enter min price (leave blank if not needed): ").strip()  
                max_price = input("Enter max price (leave blank if not needed): ").strip()  

                search_food(  
                    keyword if keyword else None,  
                    float(min_price) if min_price else None,  
                    float(max_price) if max_price else None  
                )  

            elif choice == "3":  
                fid = int(input("Enter Food ID: "))  
                qty = int(input("Enter Quantity: "))  
                place_order(user_id, fid, qty)  

            elif choice == "4":  
                view_order_history(user_id)  

            elif choice == "5":  
                user_id = None  
                print("✅ Logged out successfully.")  

if __name__ == "__main__":  
    main()

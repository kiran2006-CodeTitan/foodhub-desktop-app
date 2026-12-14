"""
database.py — the data layer for FoodHub (Tkinter + MySQL edition).
"""

import hashlib
import os
import sqlite3
import uuid

try:
    import mysql.connector as mysql_connector
except ImportError:
    mysql_connector = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MYSQL_CONFIG = {
    "host": os.environ.get("FH_MYSQL_HOST", "localhost"),
    "port": int(os.environ.get("FH_MYSQL_PORT", "3306")),
    "user": os.environ.get("FH_MYSQL_USER", "root"),
    "password": os.environ.get("FH_MYSQL_PASSWORD", "Fastrack@2029"),
    "database": os.environ.get("FH_MYSQL_DB", "foodhub_db"),
}

DELIVERY_FEE = 30
FREE_DELIVERY_ABOVE = 500
PROMOS = {"FOODHUB10": 0.10, "WELCOME50": 50}

MENU = [
    ("butter_chicken", "Murgh Makhani (Butter Chicken)",
     "Tender chicken simmered in a velvety aromatic butter tomato gravy with fresh cream.",
     340, "Curries & Gravies", "butter_chicken.png", 0, "Medium", "Bestseller"),
    ("paneer_tikka", "Tandoori Paneer Tikka Masala",
     "Smoky char-grilled cottage cheese cubes immersed in rich Mughlai gravy.",
     280, "Curries & Gravies", "paneer_tikka.png", 1, "Spicy", "Chef Special"),
    ("paneer_butter_masala", "Paneer Butter Masala",
     "Rich and creamy tomato gravy with soft paneer cubes and butter.",
     240, "Curries & Gravies", "paneer.png", 1, "Medium", "Bestseller"),
    ("veg_fried_rice", "Veg Fried Rice",
     "Wok-tossed aromatic rice tossed with fresh carrots, beans, spring onions, and soy reduction.",
     170, "Biryani & Rice", "veg_fried_rice.png", 1, "Mild", "Bestseller"),
    ("chicken_biryani", "Chicken Biryani",
     "Aromatic long-grain basmati rice cooked with tender spiced chicken chunks and traditional herbs.",
     280, "Biryani & Rice", "chicken_biryani.png", 0, "Spicy", "Chef Special"),
    ("mushroom_biryani", "Mushroom Biryani",
     "Flavorful basmati rice cooked with fresh button mushrooms, fried onions, and aromatic spices.",
     260, "Biryani & Rice", "mushroom_biryani.png", 1, "Medium", "Chef Special"),
    ("prawn_biryani", "Prawn Biryani",
     "Fragrant basmati rice layered with juicy spiced prawns, coastal herbs, and saffron.",
     360, "Biryani & Rice", "prawn_biryani.png", 0, "Spicy", "Chef Special"),
    ("mutton_biryani", "Mutton Biryani",
     "Rich and flavorful dum biryani prepared with slow-cooked tender chunks of spiced mutton.",
     390, "Biryani & Rice", "mutton_biryani.png", 0, "Extra Spicy", "Bestseller"),
    ("tandoori_chicken", "Tandoori Chicken",
     "Juicy chicken marinated in yogurt and fiery spices, charcoal-grilled to smoky perfection.",
     350, "Seafood & Meats", "tandoori_chicken.png", 0, "Spicy", "Bestseller"),
    ("fish_fry", "Goan Fish Fry",
     "Crispy shallow-fried fish fillet marinated in coastal spices, garlic, and tamarind.",
     320, "Seafood & Meats", "fish.png", 0, "Spicy", "Coastal Special"),
    ("crab_masala", "Spicy Crab Masala",
     "Fresh river crab slow-cooked in a robust, fiery onion-tomato gravy with traditional spices.",
     450, "Seafood & Meats", "crab.png", 0, "Extra Spicy", "Chef Special"),
    ("prawns_butter_garlic", "Butter Garlic Prawns",
     "Juicy prawns sautéed in rich garlic butter, aromatic herbs, and a zesty lemon reduction.",
     380, "Seafood & Meats", "prawns.png", 0, "Medium", "Bestseller"),
    ("mutton_rogan_josh", "Mutton Rogan Josh",
     "Tender chunks of mutton braised in a rich, aromatic gravy flavored with traditional Kashmiri spices.",
     420, "Seafood & Meats", "mutton.png", 0, "Spicy", "Chef Special"),
    ("manchurian", "Veg Manchurian in Hot Garlic Gravy",
     "Crisp vegetable dumplings tossed in tangy soya, ginger and green chilli reduction.",
     220, "Indo-Chinese", "manchurian.png", 1, "Spicy", None),
    ("noodles", "Wok Hakka Noodles Supreme",
     "Classic stir-fried noodles with crunchy bell peppers, cabbage and scallions.",
     190, "Indo-Chinese", "noodles.png", 1, "Medium", None),
    ("schezwan_noodles", "Fiery Schezwan Chilli Noodles",
     "Tossed in fiery homemade Schezwan sauce with crushed red chillies and greens.",
     210, "Indo-Chinese", "schezwan_noodles.png", 1, "Extra Spicy", "Chef Special"),
    ("chicken_noodles", "Chicken Noodles",
     "Stir-fried noodles tossed with tender chicken strips and veggies.",
     210, "Indo-Chinese", "chicken_noodles.png", 0, "Medium", "Popular"),
    ("chilli_chicken", "Chilli Chicken",
     "Tender chicken chunks tossed in spicy and tangy soy-chilli sauce.",
     250, "Indo-Chinese", "chilli_chicken.png", 0, "Spicy", "Spicy"),
    ("burger", "Crispy Veg Maharaja Burger",
     "Double spiced patty with crunchy lettuce, melted cheese slice and spicy mayo.",
     160, "Burgers & Fast Food", "burger.png", 1, "Mild", "Bestseller"),
    ("pizza", "Farmhouse Feast Pizza (10 inch)",
     "Stone baked crust loaded with mozzarella, capsicum, golden corn and black olives.",
     360, "Pizza & Italian", "pizza.png", 1, "Mild", "Bestseller"),
    ("chicken_pizza", "Chicken Pizza",
     "Loaded with juicy spiced chicken chunks and melted mozzarella.",
     290, "Pizza & Italian", "chicken_pizza.png", 0, "Medium", "Chef Special"),
    ("garlic_bread", "Cheesy Stuffed Garlic Breadsticks",
     "Freshly baked dough seasoned with roasted garlic butter and molten mozzarella.",
     150, "Sides & Appetizers", "garlic_bread.png", 1, "Mild", None),
    ("pasta", "Creamy Arrabbiata Penne",
     "Penne folded through a creamy red sauce with parmesan shavings and fresh basil.",
     260, "Pizza & Italian", "pasta.png", 1, "Medium", "New"),
    ("dosa", "Dosa",
     "Crispy golden fermented crepe served with fresh chutney and sambar.",
     120, "South Indian", "dosa.png", 1, "Mild", "Traditional"),
    ("pineapple_cake", "Pineapple Cake",
     "Soft sponge cake layered with sweet pineapple cream and slices.",
     110, "Desserts", "cake.png", 1, "Sweet", "Dessert"),
    ("chocolate_pastry", "Chocolate Pastry",
     "Rich, decadent chocolate sponge layered with smooth fudge frosting.",
     130, "Desserts", "pastry.png", 1, "Sweet", "Bestseller"),
    ("ice_cream", "Vanilla & Choco-Chip Ice Cream",
     "Creamy rich vanilla bean ice cream loaded with crunchy dark chocolate chips.",
     100, "Desserts", "icecream.png", 1, "Sweet", "Refreshing"),
    ("watermelon_juice", "Watermelon Juice",
     "Freshly squeezed, chilled, and refreshing natural watermelon juice.",
     90, "Beverages", "juice.png", 1, "Mild", "Refreshing"),
    ("oreo_milkshake", "Oreo Milkshake",
     "Creamy blended milkshake loaded with crushed Oreo cookies.",
     140, "Beverages", "milkshake.png", 1, "Sweet", "Sweet Treat"),
]

MYSQL_TABLES = [
    """CREATE TABLE IF NOT EXISTS users (
        id CHAR(36) PRIMARY KEY,
        name VARCHAR(80) NOT NULL,
        email VARCHAR(120) NOT NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS menu_items (
        id VARCHAR(40) PRIMARY KEY,
        name VARCHAR(120) NOT NULL,
        description VARCHAR(255),
        price INT NOT NULL,
        category VARCHAR(60) NOT NULL,
        image VARCHAR(120) NOT NULL,
        is_veg TINYINT(1) DEFAULT 1,
        spice_level VARCHAR(20),
        tag VARCHAR(20)
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS cart_items (
        user_id CHAR(36) NOT NULL,
        item_id VARCHAR(40) NOT NULL,
        qty INT NOT NULL DEFAULT 1,
        PRIMARY KEY (user_id, item_id)
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS orders (
        id CHAR(36) PRIMARY KEY,
        order_number VARCHAR(12) NOT NULL UNIQUE,
        user_id CHAR(36) NOT NULL,
        subtotal INT, discount INT, delivery_fee INT, tip INT, total INT,
        status VARCHAR(20) DEFAULT 'Preparing',
        address VARCHAR(255),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS order_items (
        id INT AUTO_INCREMENT PRIMARY KEY,
        order_id CHAR(36) NOT NULL,
        item_id VARCHAR(40), name VARCHAR(120), price INT, qty INT
    ) ENGINE=InnoDB""",
]

SQLITE_TABLES = [
    """CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS menu_items (
        id TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT, price INTEGER NOT NULL,
        category TEXT NOT NULL, image TEXT NOT NULL, is_veg INTEGER DEFAULT 1,
        spice_level TEXT, tag TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS cart_items (
        user_id TEXT NOT NULL, item_id TEXT NOT NULL, qty INTEGER NOT NULL DEFAULT 1,
        PRIMARY KEY (user_id, item_id)
    )""",
    """CREATE TABLE IF NOT EXISTS orders (
        id TEXT PRIMARY KEY, order_number TEXT NOT NULL UNIQUE, user_id TEXT NOT NULL,
        subtotal INTEGER, discount INTEGER, delivery_fee INTEGER, tip INTEGER, total INTEGER,
        status TEXT DEFAULT 'Preparing', address TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT NOT NULL,
        item_id TEXT, name TEXT, price INTEGER, qty INTEGER
    )""",
]


def hash_password(password: str, salt: str = None) -> str:
    salt = salt or uuid.uuid4().hex
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
    except ValueError:
        return False
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest() == digest


def promo_discount(subtotal: int, promo: str) -> int:
    rule = PROMOS.get(promo.strip().upper())
    if not rule:
        return 0
    return round(subtotal * rule) if rule < 1 else min(int(rule), subtotal)


class Database:
    def __init__(self):
        self.conn = None
        self.engine = None
        self._connect()
        self.create_tables()
        self.seed_menu()

    def _connect(self):
        if mysql_connector is not None:
            try:
                self.conn = mysql_connector.connect(**MYSQL_CONFIG, autocommit=False)
                self.engine = "mysql"
                print("[FoodHub] Connected to MySQL —", MYSQL_CONFIG["database"])
                return
            except Exception as exc:
                print(f"[FoodHub] MySQL unavailable ({exc.__class__.__name__}) — "
                      f"falling back to SQLite (foodhub.db).")
        self.conn = sqlite3.connect(
            os.path.join(BASE_DIR, "foodhub.db"), check_same_thread=False
        )
        self.conn.row_factory = sqlite3.Row
        self.engine = "sqlite"
        print("[FoodHub] Using local SQLite database foodhub.db")

    def _run(self, query: str, params=(), fetch=None, commit=False):
        if self.engine == "sqlite":
            query = query.replace("%s", "?")
        cur = self.conn.cursor() if self.engine == "sqlite" else self.conn.cursor(dictionary=True)
        cur.execute(query, params)
        rows = None
        if fetch == "all":
            rows = [dict(r) for r in cur.fetchall()]
        elif fetch == "one":
            row = cur.fetchone()
            rows = dict(row) if row else None
        if commit:
            self.conn.commit()
        cur.close()
        return rows

    def create_tables(self):
        statements = MYSQL_TABLES if self.engine == "mysql" else SQLITE_TABLES
        for statement in statements:
            self._run(statement, commit=True)

    def seed_menu(self):
        for dish in MENU:
            self._run(
                "REPLACE INTO menu_items (id, name, description, price, category, image, is_veg, spice_level, tag) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                dish,
                commit=True,
            )

    def close(self):
        if self.conn:
            self.conn.close()

    def register_user(self, name: str, email: str, password: str):
        email = email.strip().lower()
        if self._run("SELECT id FROM users WHERE email = %s", (email,), fetch="one"):
            return False, "This email is already registered — try logging in."
        user = {
            "id": str(uuid.uuid4()),
            "name": name.strip(),
            "email": email,
        }
        self._run(
            "INSERT INTO users (id, name, email, password_hash) VALUES (%s, %s, %s, %s)",
            (user["id"], user["name"], user["email"], hash_password(password)),
            commit=True,
        )
        return True, user

    def login_user(self, email: str, password: str):
        row = self._run(
            "SELECT id, name, email, password_hash FROM users WHERE email = %s",
            (email.strip().lower(),),
            fetch="one",
        )
        if not row or not verify_password(password, row["password_hash"]):
            return False, None, "Invalid email or password."
        return True, {"id": row["id"], "name": row["name"], "email": row["email"]}, ""

    def get_menu_items(self, search: str = ""):
        if search.strip():
            like = f"%{search.strip()}%"
            rows = self._run(
                "SELECT * FROM menu_items WHERE name LIKE %s OR description LIKE %s "
                "OR category LIKE %s ORDER BY name",
                (like, like, like),
                fetch="all",
            )
        else:
            rows = self._run("SELECT * FROM menu_items ORDER BY name", fetch="all")
        for r in rows:
            r["is_veg"] = bool(r["is_veg"])
        return rows

    def add_to_cart(self, user_id: str, item_id: str, qty: int = 1):
        row = self._run(
            "SELECT qty FROM cart_items WHERE user_id = %s AND item_id = %s",
            (user_id, item_id),
            fetch="one",
        )
        if row:
            self._run(
                "UPDATE cart_items SET qty = %s WHERE user_id = %s AND item_id = %s",
                (min(row["qty"] + qty, 20), user_id, item_id),
                commit=True,
            )
        else:
            self._run(
                "INSERT INTO cart_items (user_id, item_id, qty) VALUES (%s, %s, %s)",
                (user_id, item_id, qty),
                commit=True,
            )

    def get_cart(self, user_id: str):
        return self._run(
            "SELECT c.item_id, m.name, m.price, m.image, m.is_veg, c.qty "
            "FROM cart_items c JOIN menu_items m ON m.id = c.item_id "
            "WHERE c.user_id = %s ORDER BY m.name",
            (user_id,),
            fetch="all",
        ) or []

    def update_cart_qty(self, user_id: str, item_id: str, qty: int):
        if qty <= 0:
            self.remove_cart_item(user_id, item_id)
        else:
            self._run(
                "UPDATE cart_items SET qty = %s WHERE user_id = %s AND item_id = %s",
                (min(qty, 20), user_id, item_id),
                commit=True,
            )

    def remove_cart_item(self, user_id: str, item_id: str):
        self._run(
            "DELETE FROM cart_items WHERE user_id = %s AND item_id = %s",
            (user_id, item_id),
            commit=True,
        )

    def clear_cart(self, user_id: str):
        self._run("DELETE FROM cart_items WHERE user_id = %s", (user_id,), commit=True)

    def cart_subtotal(self, user_id: str) -> int:
        return sum(row["price"] * row["qty"] for row in self.get_cart(user_id))

    def place_order(self, user_id: str, promo: str = "", tip: int = 0, address: str = ""):
        cart = self.get_cart(user_id)
        if not cart:
            return None, "Your cart is empty — add a few dishes first."
        subtotal = sum(row["price"] * row["qty"] for row in cart)
        discount = promo_discount(subtotal, promo)
        delivery_fee = 0 if subtotal >= FREE_DELIVERY_ABOVE else DELIVERY_FEE
        total = max(subtotal - discount, 0) + delivery_fee + tip
        order = {
            "id": str(uuid.uuid4()),
            "order_number": "FH" + uuid.uuid4().hex[:6].upper(),
        }
        self._run(
            "INSERT INTO orders (id, order_number, user_id, subtotal, discount, "
            "delivery_fee, tip, total, status, address) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (order["id"], order["order_number"], user_id, subtotal, discount,
             delivery_fee, tip, total, "Preparing", address.strip()),
            commit=True,
        )
        for row in cart:
            self._run(
                "INSERT INTO order_items (order_id, item_id, name, price, qty) "
                "VALUES (%s, %s, %s, %s, %s)",
                (order["id"], row["item_id"], row["name"], row["price"], row["qty"]),
            )
        self.conn.commit()
        self.clear_cart(user_id)
        return order["order_number"], {"subtotal": subtotal, "discount": discount,
                                       "delivery_fee": delivery_fee, "total": total}

    def get_orders(self, user_id: str):
        orders = self._run(
            "SELECT * FROM orders WHERE user_id = %s ORDER BY created_at DESC",
            (user_id,),
            fetch="all",
        ) or []
        for o in orders:
            o["created_at"] = str(o["created_at"])
            o["items"] = self._run(
                "SELECT item_id, name, price, qty FROM order_items WHERE order_id = %s",
                (o["id"],),
                fetch="all",
            ) or []
        return orders
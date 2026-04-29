from flask import Flask, render_template, session, redirect, request, flash, jsonify
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.secret_key = "change-me-to-a-strong-secret"

# -----------------------
# context processor to inject user info into templates
# -----------------------

@app.context_processor
def inject_user():
    return {
        "logged_in": bool(session.get("user_id")),
        "current_username": session.get("username"),
        "is_admin": bool(session.get("is_admin")),
    }


# -----------------------
# database connection
# -----------------------

conn = mysql.connector.connect(
    host="localhost", user="root", password="Root@123", database="project_ecomm"
)

cursor = conn.cursor(dictionary=True)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(100) NOT NULL,
        email VARCHAR(255) NOT NULL UNIQUE,
        password VARCHAR(255) NOT NULL,
        is_admin TINYINT(1) DEFAULT 0
    )
    """
)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS products (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        price DECIMAL(10,2) NOT NULL,
        image VARCHAR(255) NOT NULL
    )
    """
)

# migrate existing products table if needed
cursor.execute("SHOW COLUMNS FROM products LIKE 'category'")
if not cursor.fetchone():
    cursor.execute(
        "ALTER TABLE products ADD COLUMN category VARCHAR(80) DEFAULT 'General'"
    )

cursor.execute("SHOW COLUMNS FROM products LIKE 'featured'")
if not cursor.fetchone():
    cursor.execute("ALTER TABLE products ADD COLUMN featured TINYINT(1) DEFAULT 0")

cursor.execute("SHOW COLUMNS FROM products LIKE 'in_stock'")
if not cursor.fetchone():
    cursor.execute("ALTER TABLE products ADD COLUMN in_stock TINYINT(1) DEFAULT 1")

cursor.execute("SHOW COLUMNS FROM users LIKE 'is_admin'")
if not cursor.fetchone():
    cursor.execute("ALTER TABLE users ADD COLUMN is_admin TINYINT(1) DEFAULT 0")

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS wishlist (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        product_id INT NOT NULL,
        UNIQUE KEY user_product (user_id, product_id)
    )
    """
)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS cart (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        product_id INT NOT NULL,
        quantity INT NOT NULL DEFAULT 1,
        UNIQUE KEY user_product (user_id, product_id)
    )
    """
)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS orders (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        total_amount DECIMAL(10,2) NOT NULL,
        order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status VARCHAR(50) DEFAULT 'Pending',
        shipping_address VARCHAR(255),
        phone_number VARCHAR(15)
    )
    """
)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS order_items (
        id INT AUTO_INCREMENT PRIMARY KEY,
        order_id INT NOT NULL,
        product_id INT NOT NULL,
        product_name VARCHAR(255) NOT NULL,
        price DECIMAL(10,2) NOT NULL,
        quantity INT NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
    )
    """
)

conn.commit()


# -----------------------
# create default admin account if it doesn't exist
# -----------------------

cursor.execute("SELECT * FROM users WHERE is_admin=1")
if not cursor.fetchone():
    hashed_admin_password = generate_password_hash("admin123")
    cursor.execute(
        "INSERT INTO users (username, email, password, is_admin) VALUES (%s, %s, %s, 1)",
        ("admin", "admin@ecommerce.com", hashed_admin_password),
    )
    conn.commit()


# -----------------------
# insert sample products if table is empty
# -----------------------

cursor.execute("SELECT COUNT(*) AS product_count FROM products")
product_count = cursor.fetchone()["product_count"]

if product_count == 0:
    cursor.executemany(
        "INSERT INTO products  (name, price, image, category, featured) VALUES (%s, %s, %s, %s, %s)",
        [
            # for featured products on home page
            (
                "Urban Leather Jacket",
                3499.00,
                "/static/images/p1.png",
                "Menswear",
                1,
            ),
            (
                "wool blend sweater",
                2899.00,
                "/static/images/p2.png",
                "Womenswear",
                1,
            ),
            (
                "Wireless Headphones",
                5599.00,
                "/static/images/p3.png",
                "Electronics",
                1,
            ),
            (
                "Minimal Weekend Backpack",
                1799.00,
                "/static/images/p4.png",
                "Accessories",
                1,
            ),
            
            # for mens clothing category
            ("Classic White Shirt", 499, "/static/images/mens/m1.png", "Menswear",0),
            ("Denim Jacket", 1399, "/static/images/mens/m2.png", "Menswear",0),
            ("Straight Fit Jeans", 1199, "/static/images/mens/m3.png", "Menswear",0),
            ("Casual T-Shirt", 799, "/static/images/mens/m4.png", "Menswear",0),
            ("Formal Blazer", 3499, "/static/images/mens/m5.png", "Menswear",0),
            ("Hoodie Sweatshirt", 1599, "/static/images/mens/m6.png", "Menswear",0),
            ("Cargo Pants", 1799, "/static/images/mens/m7.png", "Menswear",0),
            
            # for women's clothing category
            ("Floral Dress", 1299, "/static/images/womens/w1.png", "Womenswear",0),
            ("Black Blazer", 2499, "/static/images/womens/w2.png", "Womenswear",0),
            ("Skinny Jeans", 999, "/static/images/womens/w3.png", "Womenswear",0),
            ("White T-Shirt", 599, "/static/images/womens/w4.png", "Womenswear",0),
            ("Casual Shorts", 799, "/static/images/womens/w5.png", "Womenswear",0),
            ("Long Sleeve Top", 899, "/static/images/womens/w6.png", "Womenswear",0),
            ("Silk Blouse", 1899, "/static/images/womens/w7.png", "Womenswear",0),
            
            # for electronics category
            ("Bluetooth Speaker", 2499, "/static/images/electronics/e1.png", "Electronics",0),
            ("USB-C Phone Charger", 899, "/static/images/electronics/e2.png", "Electronics",0),
            ("Wireless Mouse", 1299, "/static/images/electronics/e3.png", "Electronics",0),
            ("4K Webcam", 3499, "/static/images/electronics/e4.png", "Electronics",0),
            ("Mechanical Keyboard", 4299, "/static/images/electronics/e5.png", "Electronics",0),
            ("Phone Stand", 499, "/static/images/electronics/e6.png", "Electronics",0),
            ("USB Hub (7-Port)", 1599, "/static/images/electronics/e7.png", "Electronics",0),
            
            # for accessories category
            ("Leather Belt", 899, "/static/images/accessories/a1.png", "Accessories",0),
            ("Canvas Messenger Bag", 2199, "/static/images/accessories/a2.png", "Accessories",0),
            ("Wool Scarf", 799, "/static/images/accessories/a3.png", "Accessories",0),
            ("Baseball Cap", 599, "/static/images/accessories/a4.png", "Accessories",0),
            ("Sunglasses", 1299, "/static/images/accessories/a5.png", "Accessories",0),
            ("Wrist Watch", 5999, "/static/images/accessories/a6.png", "Accessories",0),
            ("Leather Wallet", 699, "/static/images/accessories/a7.png", "Accessories",0),
            
            # for footwear category
            ("Running Shoes", 2999, "/static/images/footwear/f1.png", "Footwear",0),
            ("Casual Sneakers", 1799, "/static/images/footwear/f2.png", "Footwear",0),
            ("Formal Oxford Shoes", 3499, "/static/images/footwear/f3.png", "Footwear",0),
            ("Comfortable Loafers", 2199, "/static/images/footwear/f4.png", "Footwear",0),
            ("Hiking Boots", 4299, "/static/images/footwear/f5.png", "Footwear",0),
            ("Flip Flops", 599, "/static/images/footwear/f6.png", "Footwear",0),
            ("Winter Snow Boots", 3799, "/static/images/footwear/f7.png", "Footwear",0),
        ],
    )
    conn.commit()


# -----------------------
# home page route
# -----------------------


@app.route("/")
def home():
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products WHERE featured = 1 LIMIT 4")
    products = cursor.fetchall()

    cart_count = 0
    wishlist_count = 0

    if "user_id" in session:
        user_id = session["user_id"]
        cursor.execute(
            "SELECT SUM(quantity) AS total FROM cart WHERE user_id=%s", (user_id,)
        )
        cart_result = cursor.fetchone()
        if cart_result and cart_result["total"]:
            cart_count = cart_result["total"]
        cursor.execute(
            "SELECT COUNT(*) AS total FROM wishlist WHERE user_id=%s", (user_id,)
        )
        wishlist_result = cursor.fetchone()
        if wishlist_result and wishlist_result["total"]:
            wishlist_count = wishlist_result["total"]

    return render_template(
        "home.html",
        products=products,
        cart_count=cart_count,
        wishlist_count=wishlist_count,
    )


# -----------------------
# new arrival page route
# -----------------------


@app.route("/newarrivals")
def newarrivals():
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products ORDER BY id DESC LIMIT 8")
    products = cursor.fetchall()
    return render_template("newarrivals.html", products=products)


# -----------------------
# men's clothing page route
# -----------------------


@app.route("/mensclothing")
def mensclothing():
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE category='Menswear'")
    products = cursor.fetchall()
    return render_template("mensclothing.html", products=products)


# -----------------------
# women's clothing page route
# -----------------------


@app.route("/womensclothing")
def womensclothing():
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE category='Womenswear'")
    products = cursor.fetchall()
    return render_template("womensclothing.html", products=products)


# -----------------------
# accessories page route
# -----------------------


@app.route("/accessories")
def accessories():
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE category='Accessories'")
    products = cursor.fetchall()
    return render_template("accessories.html", products=products)


# -----------------------
# electronics page route
# -----------------------

@app.route("/electronics")
def electronics():
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE category='Electronics'")
    products = cursor.fetchall()
    return render_template("electronics.html", products=products)


# -----------------------
# footwear page route
# -----------------------


@app.route("/footwear")
def footwear():
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE category='Footwear'")
    products = cursor.fetchall()
    return render_template("footwear.html", products=products)


# -----------------------
# accounts page route
# -----------------------


@app.route("/accounts")
def accounts():
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    return render_template(
        "accounts.html",
        user=session.get("username"),
    )


# -----------------------
# signup handler
# -----------------------

@app.route("/signup", methods=["POST"])
def signup():
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not username or not email or not password:
        flash("All signup fields are required.", "error")
        return redirect("/accounts")

    if password != confirm_password:
        flash("Passwords do not match.", "error")
        return redirect("/accounts")

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    existing = cursor.fetchone()
    if existing:
        flash("Email is already registered.", "error")
        return redirect("/accounts")

    # ---------------
    # pasword hashing
    # ---------------

    hashed_password = generate_password_hash(password)
    cursor.execute(
        "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
        (username, email, hashed_password),
    )
    conn.commit()

    session["user_id"] = cursor.lastrowid
    session["username"] = username
    session["is_admin"] = False
    flash("Signup successful. You are now logged in.", "success")
    return redirect("/")

# -----------------------
# login handler
# -----------------------

@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        flash("Email and password are required.", "error")
        return redirect("/accounts")

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()

    if not user or not check_password_hash(user["password"], password):
        flash("Invalid email or password.", "error")
        return redirect("/accounts")
    
    # Prevent admin accounts from logging in as regular users
    if user["is_admin"]:
        flash("Admin accounts must use the admin login. Please navigate to /admin", "error")
        return redirect("/accounts")

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["is_admin"] = False
    flash("Login successful.", "success")
    return redirect("/")

# -----------------------
# logout handler
# -----------------------

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect("/accounts")


# -----------------------
# wishlist page route
# -----------------------


@app.route("/wishlist")
def wishlist():
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/accounts")

    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT products.id, products.name, products.price, products.image
        FROM wishlist
        JOIN products ON wishlist.product_id = products.id
        WHERE wishlist.user_id = %s
    """,
        (user_id,),
    )

    items = cursor.fetchall()
    return render_template("wishlist.html", items=items)


# -----------------------
# cart page route
# -----------------------


@app.route("/cart")
def cart():
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/accounts")

    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT products.id, products.name, products.price, products.image, cart.quantity
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.user_id = %s
    """,
        (user_id,),
    )

    items = cursor.fetchall()
    return render_template("cart.html", items=items)


# -----------------------------------
# all products page route with category filter
# -----------------------------------


@app.route("/products")
def products():
    cursor = conn.cursor(dictionary=True)
    
    # Get all unique categories
    cursor.execute("SELECT DISTINCT category FROM products ORDER BY category")
    categories = cursor.fetchall()
    
    # Get selected category from query parameter
    selected_category = request.args.get("category", "").strip()
    
    # Fetch products based on selected category
    if selected_category:
        cursor.execute(
            "SELECT * FROM products WHERE category=%s ORDER BY id DESC",
            (selected_category,)
        )
    else:
        cursor.execute("SELECT * FROM products ORDER BY id DESC")
    
    products_list = cursor.fetchall()
    
    return render_template(
        "products.html",
        products=products_list,
        categories=categories,
        selected_category=selected_category
    )


# -----------------------------------
# add to cart system
# -----------------------------------


@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/accounts")

    cursor = conn.cursor(dictionary=True)

    # Check if product is in stock
    cursor.execute("SELECT in_stock FROM products WHERE id=%s", (product_id,))
    product = cursor.fetchone()
    
    if not product or not product["in_stock"]:
        flash("This product is out of stock and cannot be added to cart.", "error")
        return redirect("/")

    cursor.execute(
        "SELECT * FROM cart WHERE user_id=%s AND product_id=%s", (user_id, product_id)
    )
    existing = cursor.fetchone()

    if existing:
        cursor.execute(
            "UPDATE cart SET quantity = quantity + 1 WHERE id=%s", (existing["id"],)
        )
    else:
        cursor.execute(
            "INSERT INTO cart (user_id, product_id, quantity) VALUES (%s,%s,1)",
            (user_id, product_id),
        )

    conn.commit()
    return redirect("/")


# -----------------------------------
# add to wislist
# -----------------------------------


@app.route("/add_to_wishlist/<int:product_id>")
def add_to_wishlist(product_id):
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/accounts")

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM wishlist WHERE user_id=%s AND product_id=%s",
        (user_id, product_id),
    )
    existing = cursor.fetchone()

    if not existing:
        cursor.execute(
            "INSERT INTO wishlist (user_id, product_id) VALUES (%s,%s)",
            (user_id, product_id),
        )
        conn.commit()

    return redirect("/")


# -----------------------------------
# remove from cart system
# -----------------------------------


@app.route("/remove_from_cart/<int:product_id>")
def remove_from_cart(product_id):
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/accounts")

    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM cart WHERE user_id=%s AND product_id=%s", (user_id, product_id)
    )
    conn.commit()

    return redirect("/cart")


# -----------------------------------
# remove from wishlist system
# -----------------------------------


@app.route("/remove_from_wishlist/<int:product_id>")
def remove_from_wishlist(product_id):
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/accounts")

    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM wishlist WHERE user_id=%s AND product_id=%s", (user_id, product_id)
    )
    conn.commit()

    return redirect("/wishlist")


# -----------------------------------
# checkout and order tracking
# -----------------------------------


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/accounts")

    if request.method == "POST":
        shipping_address = request.form.get("shipping_address", "").strip()
        phone_number = request.form.get("phone_number", "").strip()

        if not shipping_address or not phone_number:
            flash("Shipping address and phone number are required.", "error")
            return redirect("/checkout")

        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT products.id, products.name, products.price, cart.quantity
            FROM cart
            JOIN products ON cart.product_id = products.id
            WHERE cart.user_id = %s
        """,
            (user_id,),
        )
        cart_items = cursor.fetchall()

        if not cart_items:
            flash("Your cart is empty.", "error")
            return redirect("/cart")

        total_amount = sum(item["price"] * item["quantity"] for item in cart_items)

        cursor.execute(
            "INSERT INTO orders (user_id, total_amount, shipping_address, phone_number, status) VALUES (%s, %s, %s, %s, 'Pending')",
            (user_id, total_amount, shipping_address, phone_number),
        )
        conn.commit()

        order_id = cursor.lastrowid

        for item in cart_items:
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, product_name, price, quantity) VALUES (%s, %s, %s, %s, %s)",
                (order_id, item["id"], item["name"], item["price"], item["quantity"]),
            )
        conn.commit()

        cursor.execute("DELETE FROM cart WHERE user_id=%s", (user_id,))
        conn.commit()

        flash(
            f"Order placed successfully! Order ID: {order_id}. Total: ₹{total_amount:.2f}",
            "success",
        )
        return redirect("/order_history")

    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT products.id, products.name, products.price, products.image, cart.quantity
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.user_id = %s
    """,
        (user_id,),
    )

    items = cursor.fetchall()
    cart_total = sum(item["price"] * item["quantity"] for item in items)

    return render_template("checkout.html", items=items, cart_total=cart_total)

# -----------------------------------
# order history and details
# -----------------------------------

@app.route("/order_history")
def order_history():
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/accounts")

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT id, total_amount, order_date, status
        FROM orders
        WHERE user_id = %s
        ORDER BY order_date DESC
    """,
        (user_id,),
    )
    orders = cursor.fetchall()

    return render_template("order_history.html", orders=orders)


@app.route("/order_details/<int:order_id>")
def order_details(order_id):
    # Redirect admins to admin dashboard
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/accounts")

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT id, total_amount, order_date, status, shipping_address, phone_number FROM orders WHERE id=%s AND user_id=%s",
        (order_id, user_id),
    )
    order = cursor.fetchone()

    if not order:
        flash("Order not found.", "error")
        return redirect("/order_history")

    cursor.execute(
        "SELECT product_name, price, quantity FROM order_items WHERE order_id=%s",
        (order_id,),
    )
    order_items = cursor.fetchall()

    return render_template("order_details.html", order=order, order_items=order_items)


# ---------------------------------------------
# <<--------admin panel routes-------------->>
# ---------------------------------------------

# -----------------------
# admin login page route
# -----------------------


@app.route("/admin")
def admin_login_page():
    """Admin login page"""
    if session.get("is_admin"):
        return redirect("/admin_dashboard")
    return render_template("admin_login.html")


# -----------------------
# admin login handler
# -----------------------

@app.route("/admin_login", methods=["POST"])
def admin_login():
    """Admin login handler"""
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        flash("Email and password are required.", "error")
        return redirect("/admin")

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email=%s AND is_admin=1", (email,))
    user = cursor.fetchone()

    if not user or not check_password_hash(user["password"], password):
        flash("Invalid email or password.", "error")
        return redirect("/admin")

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["is_admin"] = True
    flash("Admin login successful.", "success")
    return redirect("/admin_dashboard")


# -----------------------
# admin dashboard route
# -----------------------

@app.route("/admin_dashboard")
def admin_dashboard():
    """Admin dashboard - list all products and orders"""
    if not session.get("is_admin"):
        flash("You must be logged in as admin.", "error")
        return redirect("/admin")

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products ORDER BY id DESC")
    products = cursor.fetchall()

    # Fetch all orders with user information
    cursor.execute("""
        SELECT o.id, o.user_id, o.total_amount, o.order_date, o.status, 
               o.shipping_address, o.phone_number, u.username, u.email
        FROM orders o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.order_date DESC
    """)
    orders = cursor.fetchall()

    return render_template("admin_dashboard.html", products=products, orders=orders)

# -----------------------
# admin add/edit/remove product routes
# -----------------------

@app.route("/admin_add_product", methods=["GET", "POST"])
def admin_add_product():
    """Add new product"""
    if not session.get("is_admin"):
        flash("You must be logged in as admin.", "error")
        return redirect("/admin")

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        price = request.form.get("price", "")
        image = request.form.get("image", "").strip()
        category = request.form.get("category", "General").strip()
        in_stock = request.form.get("in_stock") == "on"

        if not name or not price or not image:
            flash("All fields (name, price, image) are required.", "error")
            return redirect("/admin_add_product")

        try:
            price = float(price)
            if price < 0:
                raise ValueError
        except ValueError:
            flash("Price must be a valid positive number.", "error")
            return redirect("/admin_add_product")

        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "INSERT INTO products (name, price, image, category, in_stock) VALUES (%s, %s, %s, %s, %s)",
            (name, price, image, category, 1 if in_stock else 0),
        )
        conn.commit()

        flash(f"Product '{name}' added successfully!", "success")
        return redirect("/admin_dashboard")

    return render_template("admin_add_product.html")

# -----------------------
# admin edit product route
# -----------------------

@app.route("/admin_edit_product/<int:product_id>", methods=["GET", "POST"])
def admin_edit_product(product_id):
    """Edit existing product"""
    if not session.get("is_admin"):
        flash("You must be logged in as admin.", "error")
        return redirect("/admin")

    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        price = request.form.get("price", "")
        image = request.form.get("image", "").strip()
        category = request.form.get("category", "General").strip()
        in_stock = request.form.get("in_stock") == "on"

        if not name or not price or not image:
            flash("All fields (name, price, image) are required.", "error")
            return redirect(f"/admin_edit_product/{product_id}")

        try:
            price = float(price)
            if price < 0:
                raise ValueError
        except ValueError:
            flash("Price must be a valid positive number.", "error")
            return redirect(f"/admin_edit_product/{product_id}")

        cursor.execute(
            "UPDATE products SET name=%s, price=%s, image=%s, category=%s, in_stock=%s WHERE id=%s",
            (name, price, image, category, 1 if in_stock else 0, product_id),
        )
        conn.commit()

        flash(f"Product updated successfully!", "success")
        return redirect("/admin_dashboard")

    cursor.execute("SELECT * FROM products WHERE id=%s", (product_id,))
    product = cursor.fetchone()

    if not product:
        flash("Product not found.", "error")
        return redirect("/admin_dashboard")

    return render_template("admin_edit_product.html", product=product)

# -----------------------
# admin remove product route
# -----------------------

@app.route("/admin_remove_product/<int:product_id>", methods=["POST"])
def admin_remove_product(product_id):
    """Remove product"""
    if not session.get("is_admin"):
        flash("You must be logged in as admin.", "error")
        return redirect("/admin")

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT name FROM products WHERE id=%s", (product_id,))
    product = cursor.fetchone()

    if not product:
        flash("Product not found.", "error")
        return redirect("/admin_dashboard")

    cursor.execute("DELETE FROM cart WHERE product_id=%s", (product_id,))
    cursor.execute("DELETE FROM wishlist WHERE product_id=%s", (product_id,))
    cursor.execute("DELETE FROM products WHERE id=%s", (product_id,))
    conn.commit()

    flash(f"Product '{product['name']}' removed successfully!", "success")
    return redirect("/admin_dashboard")


# -----------------------
# admin toggle product stock status (AJAX)
# -----------------------

@app.route("/admin_toggle_product_stock/<int:product_id>", methods=["POST"])
def admin_toggle_product_stock(product_id):
    """Toggle product stock status"""
    if not session.get("is_admin"):
        return jsonify({"success": False, "message": "Unauthorized"})
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT in_stock FROM products WHERE id=%s", (product_id,))
    product = cursor.fetchone()
    
    if not product:
        return jsonify({"success": False, "message": "Product not found"})
    
    new_stock_status = 1 - product["in_stock"]
    cursor.execute("UPDATE products SET in_stock=%s WHERE id=%s", (new_stock_status, product_id))
    conn.commit()
    
    status_text = "In Stock" if new_stock_status else "Out of Stock"
    return jsonify({"success": True, "message": f"Product marked as {status_text}", "in_stock": new_stock_status})


# -----------------------
# admin order management routes
# -----------------------

@app.route("/admin_update_order_status/<int:order_id>", methods=["POST"])
def admin_update_order_status(order_id):
    """Update order status"""
    if not session.get("is_admin"):
        return jsonify({"success": False, "message": "Unauthorized"})
    
    data = request.get_json()
    new_status = data.get("status")
    
    if not new_status:
        return jsonify({"success": False, "message": "Status is required"})
    
    cursor = conn.cursor(dictionary=True)
    
    # Verify order exists
    cursor.execute("SELECT id FROM orders WHERE id=%s", (order_id,))
    if not cursor.fetchone():
        return jsonify({"success": False, "message": "Order not found"})
    
    # Update order status
    cursor.execute("UPDATE orders SET status=%s WHERE id=%s", (new_status, order_id))
    conn.commit()
    
    return jsonify({"success": True, "message": f"Order status updated to {new_status}"})


@app.route("/admin_get_order_details/<int:order_id>")
def admin_get_order_details(order_id):
    """Get detailed information about an order"""
    if not session.get("is_admin"):
        return jsonify({"success": False, "message": "Unauthorized"})
    
    cursor = conn.cursor(dictionary=True)
    
    # Get order details
    cursor.execute("""
        SELECT o.id, o.user_id, o.total_amount, o.order_date, o.status, 
               o.shipping_address, o.phone_number, u.username, u.email
        FROM orders o
        JOIN users u ON o.user_id = u.id
        WHERE o.id=%s
    """, (order_id,))
    order = cursor.fetchone()
    
    if not order:
        return jsonify({"success": False, "message": "Order not found"})
    
    # Get order items
    cursor.execute("""
        SELECT product_name, quantity, price FROM order_items WHERE order_id=%s
    """, (order_id,))
    items = cursor.fetchall()
    
    # Convert datetime object to string for JSON serialization
    if order and order.get('order_date'):
        order['order_date'] = order['order_date'].isoformat()
    
    return jsonify({
        "order": order,
        "items": items
    })


# -----------------------
# admin logout route
# -----------------------

@app.route("/admin_logout")
def admin_logout():
    """Admin logout"""
    session.clear()
    flash("You have been logged out.", "success")
    return redirect("/admin")


if __name__ == "__main__":
    app.run(debug=True)

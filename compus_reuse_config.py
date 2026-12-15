# import sqlite3 as sq
# con=sq.connect("compus_marketplace.db")

# cur=con.cursor()

# cur.execute("create table register(user_id INTEGER PRIMARY KEY AUTOINCREMENT, name VARCHAR(20), email VARCHAR(20) UNIQUE, password VARCHAR(20), phone VARCHAR(10))")

# cur.execute("create table categories(category_id INTEGER PRIMARY KEY AUTOINCREMENT,category_name TEXT UNIQUE NOT NULL)")

# cur.execute("create table product(product_id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL, product_name VARCHAR(20), product_type TEXT NOT NULL, description TEXT, price REAL DEFAULT 0, product_condition TEXT , product_image TEXT, status TEXT DEFAULT 'Available',created_at DATETIME DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY (user_id) REFERENCES users(user_id) )")

# cur.execute("CREATE TABLE conversations (conversation_id INTEGER PRIMARY KEY AUTOINCREMENT,product_id INTEGER NOT NULL,buyer_id INTEGER NOT NULL,seller_id INTEGER NOT NULL,created_at DATETIME DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY (product_id) REFERENCES products(product_id),FOREIGN KEY (buyer_id) REFERENCES users(user_id),FOREIGN KEY (seller_id) REFERENCES users(user_id));")

# cur.execute("CREATE TABLE messages (message_id INTEGER PRIMARY KEY AUTOINCREMENT,conversation_id INTEGER NOT NULL,sender_id INTEGER NOT NULL,message TEXT NOT NULL,sent_at DATETIME DEFAULT CURRENT_TIMESTAMP,is_read INTEGER DEFAULT 0,FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id),FOREIGN KEY (sender_id) REFERENCES users(user_id));")


# con.commit()
# con.close()


# import sqlite3 as sq

# con = sq.connect("compus_marketplace.db")
# cur = con.cursor()

# cur.execute("""
# CREATE TABLE IF NOT EXISTS register (
#     user_id INTEGER PRIMARY KEY AUTOINCREMENT,
#     name VARCHAR(20),
#     email VARCHAR(20) UNIQUE,
#     password VARCHAR(20),
#     phone VARCHAR(10)
# )
# """)

# con.commit()
# con.close()

# print("Register table created successfully")




import os
import sqlite3 as sq

from flask import *


def _load_env(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as env_file:
            for line in env_file:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


_ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
try:
    from dotenv import load_dotenv
    load_dotenv(_ENV_PATH)
except ImportError:
    _load_env(_ENV_PATH)


app=Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("SECRET_KEY environment variable is not set. Check your .env file.")

DB_PATH = os.path.join(app.root_path, "compus_marketplace.db")
UPLOAD_FOLDER = os.path.join(app.root_path, "static", "images")


def get_db():
    return sq.connect(DB_PATH)



@app.route("/")
def home():
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    con = get_db()
    cur = con.cursor()
    cur.execute("""
        SELECT product_id, user_id, product_name, product_type,
               description, price, product_condition, product_image
        FROM product
        ORDER BY product_id DESC
        LIMIT 6
    """)
    data = cur.fetchall()
    con.close()

    return render_template("dashboard.html", data=data)

@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/registerform",methods=['GET','POST'])
def registerform():
    if request.method=='POST':
        n=request.form["name"]
        e=request.form["email"]
        p=request.form["password"]
        c=request.form["phone"]

        con=get_db()
        cur=con.cursor()
        cur.execute("insert into register(name , email , password , phone) values(?,?,?,?)",[n,e,p,c])

        con.commit()
        con.close()
        session["username"] = e

        return redirect(url_for("dashboard"))
    else:
        return "something went wrong"
    
@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/loginform", methods=["GET", "POST"])
def loginform():
    if request.method == "POST":
        e = request.form["email"]
        p = request.form["password"]

        con = get_db()
        cur = con.cursor()

        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        print("Available tables:", cur.fetchall())

        cur.execute("SELECT * FROM register WHERE email=? AND password=?",[e, p])
        data = cur.fetchall()

        con.commit()
        con.close()

        if data:
            session["username"] = e
            return "<script>window.location.href='/dashboard';</script>"
        else:
            return "<script>alert('Login failed'); window.location.href='/login';</script>"

    else:
        return "error"

@app.route("/add_product")
def add_product():
    if "username" not in session:
        return redirect(url_for("login"))
    return render_template("add_product.html")


@app.route("/addit", methods=['GET', 'POST'])
def addit():
    if request.method == 'POST':
        pn = request.form["product_name"]
        pt = request.form['product_type']
        de = request.form['description']
        pr = request.form['price']
        pc = request.form['product_condition']
        pi = request.files['product_image']

        image_name = pi.filename
        pi.save("static/images/" + image_name)

        con = get_db()
        cur = con.cursor()

        cur.execute("select user_id from register where email=?", (session["username"],))
        uid = cur.fetchone()

        if uid:
            img = "images/" + image_name

            cur.execute("""
                insert into product(user_id, product_name, product_type, description, price, product_condition, product_image)
                values(?,?,?,?,?,?,?)
            """, (uid[0], pn, pt, de, pr, pc, img))

            con.commit()
            con.close()

            return redirect("/dashboard")

        else:
            con.close()
            return "error"

    else:
        return "failed"


    
@app.route("/view_product")
def view_product():
    if "username" not in session:
        return redirect(url_for("login"))
    con = get_db()
    cur = con.cursor()

    cur.execute("""
        SELECT product_id, user_id, product_name, product_type,
               description, price, product_condition, product_image
        FROM product
    """)

    data = cur.fetchall()
    con.close()

    return render_template("view_product.html", data=data)



@app.route("/contact_seller/<int:pid>")
def contact_seller(pid):
    if "username" not in session:
        return redirect(url_for("login"))

    con = get_db()
    cur = con.cursor()

    cur.execute("""
        SELECT product.product_name,
               product.product_type,
               product.description,
               product.price,
               product.product_condition,
               product.product_image,
               register.name,
               register.email,
               register.phone
        FROM product
        JOIN register
        ON product.user_id = register.user_id
        WHERE product.product_id = ?
    """, (pid,))

    data = cur.fetchone()

    con.close()

    if data:
        return render_template("contact_seller.html", data=data, pid=pid)
    else:
        return "Product not found"


@app.route("/conversations/<int:pid>")
def conversations(pid):

    if "username" not in session:
        return redirect(url_for("login"))

    con = get_db()
    cur = con.cursor()

    cur.execute(
        "SELECT user_id FROM register WHERE email=?",
        (session["username"],)
    )

    buyer = cur.fetchone()
    buyer_id = buyer[0]

    cur.execute(
        "SELECT user_id FROM product WHERE product_id=?",
        (pid,)
    )

    product = cur.fetchone()

    if not product:
        con.close()
        return "Product not found"

    seller_id = product[0]

    cur.execute("""
        SELECT conversation_id
        FROM conversations
        WHERE product_id=?
        AND buyer_id=?
        AND seller_id=?
    """, (pid, buyer_id, seller_id))

    chat = cur.fetchone()

    if chat:
        cid = chat[0]
    else:
        cur.execute("""
            INSERT INTO conversations
            (product_id, buyer_id, seller_id)
            VALUES (?, ?, ?)
        """, (pid, buyer_id, seller_id))

        cid = cur.lastrowid
        con.commit()

    con.close()

    return redirect(url_for("send_message", cid=cid))




@app.route("/send_message/<int:cid>", methods=["GET", "POST"])
def send_message(cid):

    if "username" not in session:
        return redirect(url_for("login"))

    con = get_db()
    cur = con.cursor()

    cur.execute(
        "SELECT user_id FROM register WHERE email=?",
        (session["username"],)
    )

    user = cur.fetchone()
    sender_id = user[0]

    cur.execute("""
        SELECT buyer_id, seller_id
        FROM conversations
        WHERE conversation_id=?
    """, (cid,))

    conversation = cur.fetchone()

    if not conversation:
        con.close()
        return "Conversation not found"

    if sender_id not in (conversation[0], conversation[1]):
        con.close()
        return "You cannot access this conversation"

    if request.method == "POST":

        msg = request.form["message"]

        if msg.strip():

            cur.execute("""
                INSERT INTO messages
                (conversation_id, sender_id, message)
                VALUES (?, ?, ?)
            """, (cid, sender_id, msg))

            con.commit()

        con.close()

        return redirect(url_for("send_message", cid=cid))

    cur.execute("""
        SELECT messages.message, register.name, messages.sent_at
        FROM messages
        JOIN register
        ON messages.sender_id = register.user_id
        WHERE messages.conversation_id=?
        ORDER BY messages.message_id
    """, (cid,))

    data = cur.fetchall()

    con.close()

    return render_template("chat.html", data=data, cid=cid)




@app.route("/my_conversations")
def my_conversations():

    if "username" not in session:
        return redirect(url_for("login"))

    con = get_db()
    cur = con.cursor()

    cur.execute(
        "SELECT user_id FROM register WHERE email=?",
        (session["username"],)
    )

    user = cur.fetchone()
    uid = user[0]

    cur.execute("""
        SELECT
            conversations.conversation_id,
            product.product_name,
            CASE
                WHEN conversations.buyer_id = ?
                THEN seller.name
                ELSE buyer.name
            END
        FROM conversations

        JOIN product
        ON conversations.product_id = product.product_id

        JOIN register AS buyer
        ON conversations.buyer_id = buyer.user_id

        JOIN register AS seller
        ON conversations.seller_id = seller.user_id

        WHERE conversations.buyer_id = ?
        OR conversations.seller_id = ?

    """, (uid, uid, uid))

    data = cur.fetchall()

    con.close()

    return render_template("my_conversations.html", data=data)

# 
@app.route("/my_product")
def my_product():

    if "username" not in session:
        return redirect(url_for("login"))

    con = get_db()
    cur = con.cursor()

    cur.execute("SELECT user_id FROM register WHERE email=?",(session["username"],))

    user = cur.fetchone()

    if not user:
        con.close()
        return "User not found"

    uid = user[0]

    cur.execute("SELECT * FROM product WHERE user_id=?",(uid,))

    data = cur.fetchall()

    con.close()

    return render_template("my_product.html", data=data)


@app.route("/delete_product/<int:pid>", methods=['POST'])
def delete_product(pid):

    if "username" not in session:
        return redirect(url_for("login"))

    con = get_db()
    cur = con.cursor()

    cur.execute("SELECT user_id FROM register WHERE email=?",(session["username"],))

    user = cur.fetchone()

    if user:
        uid = user[0]

        cur.execute("DELETE FROM product WHERE product_id=? AND user_id=?",(pid, uid))

        con.commit()
        con.close()

        return redirect(url_for("my_product"))

    con.close()
    return "User not found"



@app.route("/profile")
def profile():

    if "username" not in session:
        return redirect(url_for("login"))

    con = get_db()
    cur = con.cursor()

    cur.execute(
        "SELECT * FROM register WHERE email=?",
        (session["username"],)
    )

    user = cur.fetchone()

    con.close()

    if not user:
        return "User not found"

    return render_template("profile.html", user=user)


@app.route("/update_profile", methods=["GET", "POST"])
def update_profile():

    if "username" not in session:
        return redirect(url_for("login"))

    con = get_db()
    cur = con.cursor()

    if request.method == "POST":
        uid = request.form["user_id"]
        un = request.form["name"]
        em = request.form["email"]
        ps = request.form["password"]
        cn = request.form["phone"]

        cur.execute("""
            UPDATE register
            SET name=?, email=?, password=?, phone=?
            WHERE user_id=?
        """, (un, em, ps, cn, uid))

        con.commit()

        session["username"] = em

        con.close()

        return redirect(url_for("profile"))

    cur.execute(
        "SELECT * FROM register WHERE email=?",
        (session["username"],)
    )

    user = cur.fetchone()

    con.close()

    if not user:
        return "User not found"

    return render_template("update_profile.html", user=user)

@app.route("/logout")
def logout():
  session.pop("username", None)
  session.pop("user_name",None)

  return redirect("login")

@app.route("/fillter")
def fillter():
    pt=request.args.get("product_type")

    con=get_db()
    cur = con.cursor()

    if pt:
        cur.execute("select * from product where product_type=?",[pt,])

    else:
        cur.execute("select * from product ")
    
    data=cur.fetchall()

    con.commit()
    con.close()
    return render_template("view_product.html", data=data)



if __name__=="__main__":
    app.run(debug=True,port=1000)



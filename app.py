from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# ---------------- APP CONFIG ---------------- #
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = "supersecretkey"

UPLOAD_FOLDER = "static/images"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

db = SQLAlchemy(app)

# ---------------- DATABASE MODELS ---------------- #
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(50), nullable=True)
    pic = db.Column(db.String(200), nullable=True, default="images/avatar.jpeg")

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    price = db.Column(db.String(50), nullable=False)
    desc = db.Column(db.String(500), nullable=False)
    img = db.Column(db.String(200), nullable=False)

with app.app_context():
    db.create_all()

# ---------------- ROUTES ---------------- #

@app.route("/")
def home():
    products = Product.query.all()
    return render_template("feed.html", products=products, user=session.get("user"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if not email.endswith("@gmail.com"):
            flash("Invalid email. Must end with @gmail.com", "danger")
            return render_template("login.html")

        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session["user"] = {
                "name": user.username,
                "email": user.email,
                "phone": user.phone,
                "pic": user.pic
            }
            flash("Login successful!", "success")
            return redirect(url_for("home"))
        else:
            flash("Invalid credentials", "danger")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        if not email.endswith("@gmail.com"):
            flash("Invalid email. Must end with @gmail.com", "danger")
            return render_template("register.html")

        if User.query.filter_by(email=email).first():
            flash("Email already registered!", "danger")
        else:
            new_user = User(username=username, email=email, password=password)
            db.session.add(new_user)
            db.session.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))

@app.route("/add", methods=["GET", "POST"])
def add_product():
    if "user" not in session:
        flash("Please login first!", "danger")
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        desc = request.form["desc"]

        img_file = request.files["image"]
        if img_file and img_file.filename != "":
            img_path = os.path.join(UPLOAD_FOLDER, img_file.filename)
            img_file.save(img_path)
            img_url = f"images/{img_file.filename}"
        else:
            img_url = "images/hero.jpeg"

        new_product = Product(name=name, price=price, desc=desc, img=img_url)
        db.session.add(new_product)
        db.session.commit()
        flash("Product added successfully!", "success")
        return redirect(url_for("home"))

    return render_template("add.html", user=session.get("user"))

@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get(product_id)
    if not product:
        flash("Product not found!", "danger")
        return redirect(url_for("home"))
    return render_template("product_detail.html", product=product, user=session.get("user"))

@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "user" not in session:
        flash("Please login first!", "danger")
        return redirect(url_for("login"))

    user = User.query.filter_by(email=session["user"]["email"]).first()

    if request.method == "POST":
        username = request.form["name"]
        phone = request.form.get("phone", "")
        img_file = request.files.get("pic")

        if img_file and img_file.filename != "":
            img_path = os.path.join(UPLOAD_FOLDER, img_file.filename)
            img_file.save(img_path)
            pic_url = f"images/{img_file.filename}"
        else:
            pic_url = user.pic

        user.username = username
        user.phone = phone
        user.pic = pic_url
        db.session.commit()

        session["user"]["name"] = username
        session["user"]["phone"] = phone
        session["user"]["pic"] = pic_url

        flash("Profile updated!", "success")
        return redirect(url_for("profile"))

    return render_template("profile.html", user=session.get("user"))

# ---------------- RUN APP ---------------- #
if __name__ == "__main__":
    app.run(debug=True)
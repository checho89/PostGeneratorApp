from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from services.openai_service import generate_post
from config import Config
from bson.objectid import ObjectId
from flask import jsonify

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

client = MongoClient(Config.MONGO_URI)
db = client.hashtag_generator
users = db.users
posts = db.posts

@app.route("/", methods=["GET", "POST"])
def signin():
    error = None
    if request.method == "POST":
        user = users.find_one({"username": request.form["username"]})
        if user and check_password_hash(user["password"], request.form["password"]):
            session["user_id"] = str(user["_id"])
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        error = "Invalid credentials"
    return render_template("signin.html", error=error)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    if request.method == "POST":
        if users.find_one({"username": request.form["username"]}):
            error = "Username already exists"
        else:
            users.insert_one({
                "username": request.form["username"],
                "password": generate_password_hash(request.form["password"])
            })
            return redirect(url_for("signin"))
    return render_template("signup.html", error=error)

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("signin"))

    if request.method == "POST":
        result = generate_post(
            keywords=request.form["keywords"],
            platform=request.form["platform"],
            post_type=request.form["post_type"],
            tone=request.form["tone"]
        )
        posts.insert_one({
            "user_id": session["user_id"],
            "content": result
        })

    user_posts = list(posts.find({"user_id": session["user_id"]}))
    return render_template("dashboard.html", posts=user_posts, username=session["username"])

@app.route("/delete/<post_id>", methods=["DELETE"])
def delete_post(post_id):
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    posts.delete_one({
        "_id": ObjectId(post_id),
        "user_id": session["user_id"]
    })

    return jsonify({"success": True})

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("signin"))

if __name__ == "__main__":
    app.run(debug=True)

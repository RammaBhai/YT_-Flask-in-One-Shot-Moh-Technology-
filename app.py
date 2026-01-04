"""
app.py - Flask Web Application
A comprehensive example with multiple features
"""

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
    session,
)
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from pathlib import Path
import os


# Initialize Flask app
app = Flask(__name__)
app.secret_key = "your-secret-key-here"  # Change this in production

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<User {self.username}>"


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", backref=db.backref("posts", lazy=True))


# Create database tables
with app.app_context():
    db.create_all()


# Routes
@app.route("/")
def index():
    """Home page"""
    return render_template("index.html", title="Home")


@app.route("/about")
def about():
    """About page"""
    return render_template("about.html", title="About")


@app.route("/users")
def users():
    """Display all users"""
    all_users = User.query.all()
    return render_template("users.html", users=all_users, title="Users")


@app.route("/add_user", methods=["GET", "POST"])
def add_user():
    """Add a new user"""
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]

        # Check if user already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash("Username already exists!", "error")
            return redirect(url_for("add_user"))

        # Create new user
        new_user = User(username=username, email=email)
        db.session.add(new_user)
        db.session.commit()

        flash("User added successfully!", "success")
        return redirect(url_for("users"))

    return render_template("add_user.html", title="Add User")


@app.route("/api/users", methods=["GET"])
def api_users():
    """API endpoint to get all users in JSON format"""
    users = User.query.all()
    users_list = []
    for user in users:
        users_list.append(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
            }
        )
    return jsonify(users_list)


@app.route("/api/users/<int:user_id>", methods=["GET"])
def api_user(user_id):
    """API endpoint to get a specific user"""
    user = User.query.get_or_404(user_id)
    return jsonify(
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "created_at": user.created_at.isoformat(),
        }
    )


@app.route("/posts")
def posts():
    """Display all posts"""
    all_posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template("posts.html", posts=all_posts, title="Posts")


@app.route("/add_post", methods=["GET", "POST"])
def add_post():
    """Add a new post"""
    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]

        # For simplicity, using first user as author
        # In a real app, you'd get the logged in user
        author = User.query.first()

        if author:
            new_post = Post(title=title, content=content, user_id=author.id)
            db.session.add(new_post)
            db.session.commit()
            flash("Post added successfully!", "success")
            return redirect(url_for("posts"))
        else:
            flash("No users found. Please add a user first.", "error")

    return render_template("add_post.html", title="Add Post")


# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html", title="Page Not Found"), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template("500.html", title="Internal Server Error"), 500


# Template context processor
@app.context_processor
def inject_year():
    return {"current_year": datetime.now().year}


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

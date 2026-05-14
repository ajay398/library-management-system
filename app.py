from flask import Flask, redirect, render_template, url_for, session, request
from modules.user import User
from modules.book import Book
from modules.issue_book import IssueBook

app = Flask(__name__)
app.secret_key = "library_project_secret"


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/login", methods=["POST", "GET"])
def login():
    if request.method == 'POST':
        user_obj = User("", request.form["email"], request.form["password"])
        user = user_obj.login()

        if isinstance(user, dict):
            session["user_id"] = user["user_id"]
            session["user_name"] = user["name"]
            session["role"] = user["role"]

            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            else:
                return redirect(url_for("user_dashboard"))
        else:
            return user

    return render_template("login.html")


@app.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        user_obj = User(
            request.form["name"],
            request.form["email"],
            request.form["password"]
        )
        user = user_obj.register()

        if user == "User Registered Successfully":
            return redirect(url_for("login"))
        else:
            return user

    return render_template("register.html")


@app.route("/admin")
def admin_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Access Denied!", 403

    issue_obj = IssueBook()
    return_requests = issue_obj.get_return_requests()

    return render_template("admin_dashboard.html", return_requests=return_requests)


@app.route("/user-dashboard")
def user_dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "user":
        return "Access Denied", 403

    issue_obj = IssueBook()
    issued_books = issue_obj.get_user_issued_books(session["user_id"])

    return render_template("user_dashboard.html", issued_books=issued_books)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/manage-books")
def manage_books():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Access Denied", 403

    book_obj = Book()
    books = book_obj.view_books()

    return render_template("manage_books.html", books=books)


@app.route("/add_book", methods=["POST", "GET"])
def add_book():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Access Denied", 403

    if request.method == 'POST':
        book_obj = Book(
            request.form['title'],
            request.form["author"],
            request.form["category"],
            int(request.form["quantity"])
        )
        book_obj.add_book()
        return redirect(url_for("manage_books"))

    return render_template("add_book.html")


@app.route("/update-book/<int:book_id>", methods=["POST", "GET"])
def update_book(book_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Access Denied", 403

    book_obj = Book()

    if request.method == "POST":
        book_obj = Book(
            request.form["title"],
            request.form["author"],
            request.form["category"],
            int(request.form["quantity"])
        )
        book_obj.update_book(book_id)
        return redirect(url_for("manage_books"))

    book = book_obj.db.fetch_one("SELECT * FROM books WHERE book_id=%s", (book_id,))
    return render_template("update_book.html", book=book)


@app.route("/delete-book/<int:book_id>")
def delete_book(book_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Access Denied!", 403

    book_obj = Book()
    book_obj.delete_book(book_id)

    return redirect(url_for("manage_books"))


@app.route("/view-books")
def view_books():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "user":
        return "Access Denied", 403

    book_obj = Book()
    books = book_obj.view_books()

    return render_template("view_books.html", books=books)


@app.route("/issue-requests")
def issue_requests():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get('role') != "admin":
        return "Access Denied!", 403

    issue_obj = IssueBook()
    requests = issue_obj.get_all_requests()

    return render_template("issue_requests.html", requests=requests)


@app.route("/approve/<int:issue_id>")
def approve(issue_id):
    if "user_id" not in session or session.get("role") != "admin":
        return "Access Denied!", 403

    issue = IssueBook()
    issue.approve_request(issue_id)
    return redirect(url_for("issue_requests"))


@app.route("/deny/<int:issue_id>")
def deny(issue_id):
    if "user_id" not in session or session.get("role") != "admin":
        return "Access Denied!", 403

    issue = IssueBook()
    issue.deny_request(issue_id)
    return redirect(url_for("issue_requests"))


@app.route("/return-request/<int:issue_id>")
def return_request(issue_id):
    if "user_id" not in session or session.get("role") != "user":
        return "Access Denied!", 403

    issue = IssueBook()
    issue.request_return(issue_id)
    return redirect(url_for("user_dashboard"))


@app.route("/approve-return/<int:issue_id>")
def approve_return(issue_id):
    if "user_id" not in session or session.get("role") != "admin":
        return "Access Denied!", 403

    issue = IssueBook()
    issue.approve_return(issue_id)
    return redirect(url_for("admin_dashboard"))


@app.route("/reject-return/<int:issue_id>")
def reject_return(issue_id):
    if "user_id" not in session or session.get("role") != "admin":
        return "Access Denied!", 403

    issue = IssueBook()
    issue.reject_return(issue_id)
    return redirect(url_for("admin_dashboard"))


@app.route("/request-book/<int:book_id>")
def request_book(book_id):
    if "user_id" not in session or session.get("role") != "user":
        return "Access Denied!", 403

    issue = IssueBook(book_id, session["user_id"])
    issue.request_book()
    return redirect(url_for("view_books"))


@app.route("/users")
def users():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Access Denied", 403

    user_obj = User("", "", "")
    all_users = user_obj.get_all_users()

    return render_template("users.html", users=all_users)


@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Access Denied", 403

    issue_obj = IssueBook()
    book_history = issue_obj.get_all_history()

    return render_template("history.html", history=book_history)


@app.route("/delete-user/<int:user_id>")
def delete_user(user_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Access Denied", 403

    user_obj = User("", "", "")
    message = user_obj.delete_user(user_id)

    print("DELETE USER:", message)  # debug

    return redirect(url_for("users"))


@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_obj = User("", "", "")

    # UPDATE NAME
    if request.method == "POST":
        new_name = request.form["name"]
        user_obj.update_name(session["user_id"], new_name)

        # update session also
        session["user_name"] = new_name

        return redirect(url_for("profile"))

    # GET USER DATA
    user = user_obj.get_user_by_id(session["user_id"])

    return render_template("profile.html", user=user)


if __name__ == "__main__":
    app.run(debug=True)
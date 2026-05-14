from modules.database import Database

class IssueBook:

    def __init__(self, book_id=None, user_id=None):
        self.book_id = book_id
        self.user_id = user_id
        self.db = Database()

    # ===============================
    # 📚 Request Book
    # ===============================
    def request_book(self):
        book = self.db.fetch_one(
            "SELECT * FROM books WHERE book_id=%s",
            (self.book_id,)
        )

        if not book:
            return "Book Not Found"

        if book["quantity"] <= 0:
            return "Book not available"

        existing = self.db.fetch_one(
            "SELECT * FROM issues WHERE book_id=%s AND user_id=%s AND status='Pending'",
            (self.book_id, self.user_id)
        )

        if existing:
            return "Already requested"

        self.db.query_execute(
            "INSERT INTO issues(book_id,user_id,status) VALUES(%s,%s,'Pending')",
            (self.book_id, self.user_id)
        )

        return "Request Sent Successfully"

    # ===============================
    # ✅ Approve Request
    # ===============================
    def approve_request(self, issue_id):
        issue = self.db.fetch_one(
            "SELECT * FROM issues WHERE issue_id=%s",
            (issue_id,)
        )

        if not issue:
            return "Request not found"

        self.db.query_execute(
            "UPDATE issues SET status='Approved' WHERE issue_id=%s",
            (issue_id,)
        )

        self.db.query_execute(
            "UPDATE books SET quantity=quantity-1 WHERE book_id=%s",
            (issue["book_id"],)
        )

        return "Approved"

    # ===============================
    # ❌ Deny Request
    # ===============================
    def deny_request(self, issue_id):
        self.db.query_execute(
            "UPDATE issues SET status='Denied' WHERE issue_id=%s",
            (issue_id,)
        )
        return "Denied"

    # ===============================
    # 📋 All Requests
    # ===============================
    def get_all_requests(self):
        query = """
        SELECT 
            issues.issue_id,
            users.name AS user_name,
            books.title AS book_title,
            issues.status
        FROM issues
        JOIN users ON issues.user_id = users.user_id
        JOIN books ON issues.book_id = books.book_id
        """
        return self.db.fetch_all(query)

    # ===============================
    # 🔁 REQUEST RETURN
    # ===============================
    def request_return(self, issue_id):
        issue = self.db.fetch_one(
            "SELECT * FROM issues WHERE issue_id=%s",
            (issue_id,)
        )

        if not issue:
            return "Not Found"

        if issue["status"] != "Approved":
            return "Not issued"

        if issue.get("return_status") == "Pending":
            return "Already requested"

        self.db.query_execute(
            "UPDATE issues SET return_status='Pending' WHERE issue_id=%s",
            (issue_id,)
        )

        return "Return requested"

    # ===============================
    # ✅ APPROVE RETURN
    # ===============================
    def approve_return(self, issue_id):
        issue = self.db.fetch_one(
            "SELECT * FROM issues WHERE issue_id=%s",
            (issue_id,)
        )

        if not issue:
            return "Not found"

        self.db.query_execute(
            "UPDATE issues SET return_status='Approved', return_date=CURDATE() WHERE issue_id=%s",
            (issue_id,)
        )

        self.db.query_execute(
            "UPDATE books SET quantity=quantity+1 WHERE book_id=%s",
            (issue["book_id"],)
        )

        return "Return Approved"

    # ===============================
    # ❌ REJECT RETURN
    # ===============================
    def reject_return(self, issue_id):
        self.db.query_execute(
            "UPDATE issues SET return_status='Rejected' WHERE issue_id=%s",
            (issue_id,)
        )
        return "Rejected"

    # ===============================
    # 🔁 RETURN REQUESTS
    # ===============================
    def get_return_requests(self):

        query = """
        SELECT 
            issues.issue_id,
            users.name AS user_name,
            books.title AS book_title,
            issues.return_status
        FROM issues
        JOIN users ON issues.user_id = users.user_id
        JOIN books ON issues.book_id = books.book_id
        WHERE issues.return_status = 'Pending'
        """

        data = self.db.fetch_all(query)

        print("DEBUG RETURN REQUESTS:", data)  # 🔥 DEBUG LINE

        return data

    # ===============================
    # 👤 USER PANEL
    # ===============================
    def get_user_issued_books(self, user_id):
        query = """
        SELECT 
            issues.issue_id,
            books.title,
            issues.status,
            issues.return_status
        FROM issues
        JOIN books ON issues.book_id = books.book_id
        WHERE issues.user_id=%s
        """
        return self.db.fetch_all(query, (user_id,))
    

    def get_all_history(self):

        query = """
        SELECT 
            users.name AS user_name,
            books.title AS book_title,
            issues.status,
            issues.return_status,
            issues.issue_date,
            issues.return_date
        FROM issues
        JOIN users ON issues.user_id = users.user_id
        JOIN books ON issues.book_id = books.book_id
        ORDER BY issues.issue_id DESC
        """

        data = self.db.fetch_all(query)
        return data
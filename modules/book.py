from modules.database import Database

class Book:

    def __init__(self,title=None,author=None,category=None,quantity=None):
        self.title=title
        self.author=author
        self.category=category
        self.quantity=quantity
        self.db=Database()

    def add_book(self):
        if not self.title or not  self.author:
            self.db.close_connection()
            return "Title and Author required"
        
        if self.quantity<0:
            self.db.close_connection()
            return "Invalid quantity"
        
        query ="""INSERT INTO books(title,author,category,quantity) VALUES(%s,%s,%s,%s)"""
        values=(self.title,
                self.author,
                self.category,
                self.quantity)
        
        self.db.query_execute(query,values)
        self.db.close_connection()
        return "Add Book Successful!"
    
    def view_books(self):
        query="""SELECT * FROM books"""
        
        all_books=self.db.fetch_all(query)
        self.db.close_connection()
        # check books
        if all_books:
            return all_books
        else:
            return  []
        
    def delete_book(self,book_id):
        query="""SELECT * FROM books
                 WHERE book_id=%s"""
        values=(book_id,)
        book=self.db.fetch_one(query,values)
        
        # check book 
        if not book:
            self.db.close_connection()
            return "Book not found"

        query = """DELETE FROM books WHERE book_id=%s"""
        values=(book_id,)

        self.db.query_execute(query,values)
        self.db.close_connection()
        return "Book deleted successfully"
        
        
        
    def update_book(self,book_id):
        query="""SELECT * FROM books WHERE book_id=%s"""
        values=(book_id,)

        book=self.db.fetch_one(query,values)

        if not book:
            self.db.close_connection()
            return "Book Not Found"
    
        if not self.title or not  self.author:
            self.db.close_connection()
            return "Title and Author required"
        if self.quantity<0:
            self.db.close_connection()
            return "Invalid quantity"
        
        query="""UPDATE books 
                 SET title=%s,author=%s,category=%s,quantity=%s WHERE book_id=%s
                 """
        values=(self.title,
                self.author,
                self.category,
                self.quantity,
                book_id)
        self.db.query_execute(query,values)
        self.db.close_connection()
        return "Book Updated Successfully"
            


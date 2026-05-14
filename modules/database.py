import mysql.connector

class Database:
    def __init__(self):
        self.conn=mysql.connector.connect(
            host="localhost",
            user="root",
            password="729698",
            database="library_db"
        )

        self.cursor = self.conn.cursor(dictionary=True)
    
    def query_execute(self,query,values=None):
        self.cursor.execute(query,values or ())
        self.conn.commit()
    
    def fetch_one(self,query,values=None):
        self.cursor.execute(query,values or ())
        return self.cursor.fetchone()
    
    def fetch_all(self,query,values=None):
        self.cursor.execute(query,values or ())
        return self.cursor.fetchall()
    
    def close_connection(self):
        self.cursor.close()
        self.conn.close()
from modules.database import Database

class User:
    def __init__(self,name,email,password,role="user"):
        self.name=name
        self.email=email
        self.password=password
        self.role=role
        self.db=Database()
    
    def register(self):
         # Check existing user
         query="""SELECT * FROM users WHERE email=%s"""
         values=(self.email,)
         existing_user =self.db.fetch_one(query,values)

         if existing_user:
             self.db.close_connection()
             return "User already registered"

         # Insert new user
         query="""INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,%s)"""
         values=(self.name,self.email,self.password,self.role)
        
         self.db.query_execute(query,values)
         self.db.close_connection()
         return "User Registered Successfully"
    
    def login(self):
        query="""SELECT * FROM users
              WHERE email=%s"""
        values=(self.email,)

        user = self.db.fetch_one(query,values)
        self.db.close_connection()

        if not user:
            self.db.close_connection()
            return "User not registered"
        
        if user["password"]==self.password:
            
            return user
        else:
            self.db.close_connection()
            return "Invalid Password"
        

    def get_all_users(self):
        query = "SELECT user_id, name, email, role FROM users"
        users = self.db.fetch_all(query)
        return users
    

    # delete 
    def delete_user(self, user_id):

            # ❌ Prevent deleting admin
            user = self.db.fetch_one(
                "SELECT role FROM users WHERE user_id=%s",
                (user_id,)
            )

            if not user:
                return "User not found"

            if user["role"] == "admin":
                return "Cannot delete admin"

            # ❌ Check if user has active issued books
            active_issue = self.db.fetch_one(
                "SELECT * FROM issues WHERE user_id=%s AND status='Approved' AND (return_status IS NULL OR return_status!='Approved')",
                (user_id,)
            )

            if active_issue:
                return "User has unreturned books"

            # ✅ Safe to delete
            self.db.query_execute(
                "DELETE FROM users WHERE user_id=%s",
                (user_id,)
            )

            return "User deleted successfully"
        

        # user edit fun
    def get_user_by_id(self, user_id):
        query = "SELECT user_id, name, email FROM users WHERE user_id=%s"
        user = self.db.fetch_one(query, (user_id,))
        return user


    def update_name(self, user_id, new_name):

        if not new_name or new_name.strip() == "":
            return "Name cannot be empty"

        self.db.query_execute(
            "UPDATE users SET name=%s WHERE user_id=%s",
            (new_name, user_id)
        )

        return "Name updated successfully"
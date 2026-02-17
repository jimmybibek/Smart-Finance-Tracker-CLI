import sqlite3
import os

current_dir=os.path.dirname(os.path.abspath(__file__))
project_dir=os.path.dirname(current_dir)
db_folder=os.path.join(project_dir,"data")
db_name="finance.db"
db_path=os.path.join(db_folder,db_name)

def get_connection():
    if not os.path.exists(db_folder):
        os.makedirs(db_folder)
    return sqlite3.connect(db_path)

def initialize_db():
    conn=get_connection() 
    cursor=conn.cursor() 

    #db_table for user details 
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users( 
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_type TEXT NOT NULL,   -- company or person
        name TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL,
        email TEXT,
        phone TEXT,
        password_hash TEXT NOT NULL                  
    );
    ''')

    #db_table of user tranaction
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS transactions(         
        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        type TEXT NOT NULL,   -- 'income' or 'expanse'
        category TEXT NOT NULL,   -- e.g, salary,rent,food,......many more
        amount REAL NOT NULL,
        date TEXT NOT NULL,  -- Format: yyyy-mm-dd
        FOREIGN KEY(user_id) REFERENCES users(user_id )
    );
    ''')

    conn.commit()
    conn.close()

    print(f"✅ Database initialized successfully at:{db_path}")

if __name__=="__main__":
    initialize_db()



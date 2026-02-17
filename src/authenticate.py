import sqlite3
import bcrypt
from getpass import getpass
from src.database_connection import get_connection

def register_user():
    print("\n---📝 REGISTER NEW ACCOUNT ---")

    while True:
        choice=input("Are you a (1) Person or (2) Company?\nEnter '1' or '2':").strip()
        if choice=='1':
            user_type="Person"
            break
        elif choice=='2':
            user_type="Company"
        else:
            print("❌ Invalid choice. Please enter '1' or'2'. ")  


    name = input("Enter Full Name/Company Name:").strip()
    username = input("Enter a unique Usename:").strip()  
    email = input("Enter the email:").strip()
    phno = input("Enter the phone no:").strip() 
    password=getpass("Enter Password:")  
    confirm_password=getpass("ReEnter password:") 

    if password!=confirm_password:
        print("❌ Passwords do not match. Registration failed.")
        return  
    
    password_bytes=password.encode("utf-8")
    salt=bcrypt.gensalt(rounds=12)
    hashed_password=bcrypt.hashpw(password_bytes,salt)

    conn=get_connection()
    cursor=conn.cursor()

    try:
        cursor.execute('''
            INSERT INTO users 
            (user_type, name, username, email, phone, password_hash)
            VALUES (?, ?, ?, ?, ?, ?);
            ''',(user_type, name, username, email, phno, hashed_password))
        conn.commit()
        print(f"✅ Account created Successfully!\nWELCOME🙂,{name}")
        
    except sqlite3.IntegrityError:
        print("❌ Error: That username already exists. please try a different one.")
    except Exception as e:
        print(f"❌ An error occured:{e}") 
    finally:
        conn.close()  


def login_user():
    print("\n---🔐 LOGIN ---") 
    username=input("Enter username:").strip()
    password=getpass("password:") 

    conn=get_connection()
    cursor=conn.cursor()

    cursor.execute('SELECT user_id, user_type, name, password_hash FROM users WHERE username = ?',(username,))
    user=cursor.fetchone()
    conn.close()

    if user:
        stored_hash=user[3]
        if bcrypt.checkpw(password.encode('utf-8'),stored_hash):
            print(f"✅ Login successful! \nWelcome,{user[2]} ({user[1]})")
            return user[0]
        else:
            print("❌ Invalid Password.")    
    else:
        print("❌ User not found.") 
        return None   


if __name__=="__main__":
    print("1. Register\n2. Login")
    choice=input("> Choose option:")
    if choice=="1":
        register_user()
    elif choice=="2": 
        user_id=login_user()
        print(f"\nLogged in User ID:{user_id}")       
    else:
        print("Invalid entry")      




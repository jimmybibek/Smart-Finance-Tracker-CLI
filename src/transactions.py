from datetime import datetime
import sqlite3
from tabulate import tabulate
from src.database_connection import get_connection

def add_tranactions(userid,transaction_type):
    print(f"--- ADD {transaction_type.upper()} ---")

    category=input(f"Enter '{transaction_type}' (e.g., Salary,Rent,Food):")

    while True:
        try:
            amount=float(input("Enter amonut(RS.):"))
            if amount<=0:
                print("❌ Amount should be positive.")
                continue
            break 
        except ValueError:
            print("❌ Invalid input. pleace enter a number.") 

    while True:
        try:        
            date=input("Enter the Date in this format👉 (YYYY-MM-DD):").strip()
            obj_date=datetime.strptime(date,"%Y-%m-%d")
            str_date=obj_date.strftime("%Y-%m-%d")
            break
        except ValueError:
            print("❌ Invalid Date format. only use 👉 (YYYY-MM-DD)")    


    try:
        conn=get_connection()
        with conn:
            cursor=conn.cursor()
            cursor.execute('''
            INSERT INTO transactions
            (user_id, type, category, amount, date)
            VALUES (?, ?, ?, ?, ?);
            ''',(userid,transaction_type,category,amount,str_date))

        print(f"\n✅ {transaction_type} of {amount} saved successfully!!")    
    except Exception as e:
        print(f"❌ Error saving transactions:{e}")   
    finally:
        conn.close()       

def view_history(userid):
    print("\n---------📜 TRANACTION HOSTROY---------")

    target_year=input("\n>Enter 'Year'(eg.2012) or press Enter for ALL:").strip()
    try:
        conn=get_connection()
        cursor=conn.cursor()

        if target_year:
            print(f"\n🔍 Showing tranactions for - {target_year}")
            query='''
            SELECT date,type,category,amount 
            FROM transactions 
            WHERE user_id = ? AND strftime('%Y',date) = ?
            ORDER BY date DESC
            '''
            params=(userid,target_year)
        else:
            print(f"\n🔍 Showing tranactions for - {target_year}")
            query='''
            SELECT date,type,category,amount 
            FROM transactions 
            WHERE user_id=?
            ORDER BY date DESC
            '''
            params=(userid,)  



        cursor.execute(query,params)
        rows=cursor.fetchall()
        if not rows:
            print("No tranaction found yet.🚫")
        else:
            head=["Date","Type","Category/Source","Amount"] 
            print(tabulate(rows,headers=head,tablefmt="grid")) 

    except Exception as e:
        print(f"❌ Issue fetching history:{e}") 

    finally:
        conn.close()    


if __name__=="__main__":
    print("Tesing tranaction file: Assumind user id = 1")
    choice = input("1. Add Income\n2. Add Expense\n3. ViewHistory\nChoose: ")
    if choice=='1':
        add_tranactions(1,'Income')
    elif choice=='2':
        add_tranactions(1,'Expense')
    elif choice=="3":
        view_history(1)
    else:
        print("❌ Invalid Entry")       






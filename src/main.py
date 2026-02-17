import sys
from src import authenticate
from src import transactions
from src import analysis_chartGenerate
from src.database_connection import initialize_db
if __name__=="__main__":
    initialize_db()

    while True:
        print("="*35)
        print(" 🏦 WELCOME TO EXPANCE TRACKER 🏦")
        print("="*35)
        print("1. login")
        print("2. Create account")
        print("3. exit")

        choice=input("\n> Enter Choie:")

        if choice=='1': #login
            user_id = authenticate.login_user()
            while True:
                print("\n------🖥️  FINANCE TRACKER DASHBOARD ------")
                print("1.➕ Add Income")
                print("2.➖ Add Expense")
                print("3.📜 Tranaction History")
                print("4.📊 Analysis & Report (Charts/PDF)")
                print("5.📤 Logout")

                choice=input("\n> Enter choice:").strip()

                if choice=='1':
                    transactions.add_tranactions(user_id,'Income')
                elif choice=='2':
                    transactions.add_tranactions(user_id,'Expense') 
                elif choice=='3':
                    transactions.view_history(user_id)
                elif choice=='4':
                    analysis_chartGenerate.generate_analytics(user_id)
                elif choice=='5': #logout
                    print("\n📤✅ Successfully Logout\n")
                    break
                else:
                    print("❌ Invalid entry.Try again!")
        elif choice=='2': 
            authenticate.register_user()
            pass
        elif choice=='3':
            sys.exit("\n📤✅ Successfully Exit\n")
        else:
            print("Error: invalid entry!!! press only ['1','2','3']")    

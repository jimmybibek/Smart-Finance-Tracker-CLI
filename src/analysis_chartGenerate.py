import pandas as pd
import matplotlib.pyplot as plt
from tabulate import tabulate
import numpy as np
from fpdf import FPDF
import os 
from src.database_connection import get_connection

report_folder="resource"
def get_data(user_id):
    
    conn=get_connection()
    query="SELECT type, category, amount, date FROM transactions WHERE user_id =?"
    df=pd.read_sql_query(query,conn, params=(user_id,))
    conn.close()
    if not df.empty:
        df['date']=pd.to_datetime(df['date'])

    return df
    
def show_chart_by_type(filtered_df,tranaction_type,year): 

    df_year = filtered_df[filtered_df['date'].dt.year == int(year)]
    monthly_data=df_year.set_index('date').resample('ME')['amount'].sum()
    full_renge = pd.date_range(start=f'{year}-01-01',end=f'{year}-12-31',freq='ME')
    monthly_data=monthly_data.reindex(full_renge, fill_value=0)

    months = monthly_data.index.strftime('%b')
    values=monthly_data.values

    plt.figure(figsize=(12,6))
    plt.bar(months,values,color='skyblue',label='Volume',alpha=0.7)
    plt.plot(months,values, marker='o',linestyle='-',color='blue',label='Trend',linewidth=2)
    plt.title(f"{tranaction_type} Monthly Trend-{year}")
    plt.xlabel('Month')
    plt.ylabel('Amount(₹)')
    plt.grid(axis='y',linestyle='--',alpha=0.7)
    plt.legend()
    print(f"📈 Opening {tranaction_type} dashboard for year:-'{year}' ")
    plt.show()

def show_total_chart(df,year, save_pdf=False):
    df_year=df[df['date'].dt.year == int(year)]
    if df_year.empty:
        print("❌ No transaction data found in year:-{year}") 
        return None,None,None,None
    
    pivot_df = df_year.pivot_table(index=df_year['date'].dt.month,columns='type',values='amount', aggfunc='sum').fillna(0)
    pivot_df=pivot_df.reindex(range(1,13),fill_value=0)

    if 'Income' not in pivot_df.columns: pivot_df['Income']=0
    if 'Expense' not in pivot_df.columns: pivot_df['Expense']=0
    pivot_df['Savings']=pivot_df['Income']-pivot_df['Expense']

    total_income=pivot_df['Income'].sum()
    total_expense=pivot_df['Expense'].sum()
    total_saveings=total_income-total_expense

    months=['JAN','FEB','MAR','APR','MAY','JUNE','JULY','AUG','SEP','OCT','NOV','DEC']
    x=np.arange(len(months))
    width=0.25
    plt.figure(figsize=(12,6))
    plt.bar(x-width,pivot_df['Income'],width,label='Income',color='green')
    plt.bar(x,pivot_df['Expense'], width, label='Expense',color='red')
    plt.bar(x+width, pivot_df['Savings'], width, label='Savings',color='blue')

    plt.title(f'Finatial Monthly Analysis:-{year}')
    plt.xlabel('Month')
    plt.ylabel('Amount (₹)')
    plt.xticks(x,months)
    plt.legend()
    plt.grid(axis='y',linestyle='--',alpha=0.5)

    if save_pdf:
        if not os.path.exists(report_folder):
            os.makedirs(report_folder)
        chart_path=os.path.join(report_folder,'chart.png')
        plt.savefig(chart_path)
        plt.close()

        return chart_path,total_income,total_expense,total_saveings
    else:
        print(f"📊 Opening Yearly Dashboard for{year}...")
        plt.show()
        return None,None,None,None    


def downlode_pdf_report(chart_path,year,income,expense,savings):

    pdf=FPDF()
    pdf.add_page()
    pdf.set_font('Arial',size=16)

    pdf.cell(200,10,txt=f"Finantial Report - {year}",ln=True,align='c')
    pdf.ln(10)

    pdf.set_font('Arial',size=12)
    pdf.cell(200,10,txt=f"Total Income - Rs. {income}",ln=True)
    pdf.cell(200,10,txt=f"Total Expense - Rs. {expense}",ln=True)
    pdf.cell(200,10,txt=f"Net Saings - Rs. {savings}",ln=True)
    pdf.ln(10)


    if chart_path:
        pdf.image(chart_path,x=5,y=60,w=200)

    pdf_output_path = os.path.join(report_folder, f'report_{year}.pdf')
    pdf.output(pdf_output_path)
    print(f"✅ Pdf downlode successfully at:{pdf_output_path}")  


def generate_analytics(user_id):
    df=get_data(user_id)

    if df.empty:
        print("❌ No data found. Please add tranaction first")
        return 

    print("\n-------------------------------------------")
    print("         💰 FINANTIAL STATUS 💰             ")
    print("-------------------------------------------")

    total_income=df[df['type']=="Income"]["amount"].sum()
    total_expense=df[df['type']=='Expense']['amount'].sum()
    total_saveings=total_income-total_expense

    print(f'\n📈 TOTAL INCOME ALL COMBINED: ₹{total_income}')
    print(f'📉 TOTAL EXPANCE ALL COMBINED: ₹{total_expense}')
    print(f'💰 TOTAL SAVINGS ALL COMBINED: ₹{total_saveings}')
    
    print("\n-------------------------------------------")
    
    while True:
        print("\nWHAT DO YOU WANT TO SEE")
        print("1.📈 Income History (Table + Charts)")
        print("2.🛒 Expense History (Table + Charts)")
        print("3.🎯📆 Full Year Analysis (Table + Charts)")
        print("4.🔙 Back To Main Menu")

        choice=input("\n> Enter choice:").strip()

        if choice=='1':
            year=input("\n>Enter 'Year'(eg.2012):").strip()

            filtered_df=df[(df['type']=='Income') & (df['date'].dt.year == int(year))]
            if filtered_df.empty:
                print(f"❌ No Income data found in year:-{year}") 
                continue

            print(f'\n---- Total Income History Only 📈 ----\n')
            print(tabulate(filtered_df[['date','amount','category']],headers='keys',tablefmt='grid',showindex=False))
            
            while True:
                sub_choice=input("\n>Enter 'y' to see chart or 'n' for No:").strip()
                if sub_choice.lower() != 'n':
                    show_chart_by_type(filtered_df,'Income',year)
                    break
                elif sub_choice.lower() == 'n':
                    break
                else:
                    print("❌ Invalid entry.Try again!\n")   

        elif choice=='2':
            year=input("\n>Enter 'Year'(eg.,2012):").strip()

            filtered_df=df[(df['type']=='Expense') & (df['date'].dt.year == int(year))]
            if filtered_df.empty:
                print(f"❌ No Expense data found in year:-{year}") 
                continue

            print(f'\n-------- Total Expense History Only 📈 --------\n')
            print(tabulate(filtered_df[['date','amount','category']],headers='keys',tablefmt='grid',showindex=False))
            
            while True:
                sub_choice=input("\n>Enter 'y' to see chart or 'n' for No:").strip()
                if sub_choice.lower() != 'n':
                    show_chart_by_type(filtered_df,'Expense',year)
                    break
                elif sub_choice.lower() == 'n':
                    break
                else:
                    print("❌ Invalid entry.Try again!\n")
        elif choice=='3':
            year=input("\n>Enter 'Year'(eg.,2012):").strip()
            show_total_chart(df,year, save_pdf=False)

            downlode_choice=input("\n>Do you want to downlode the pdf? [y/n]:").strip()
            if downlode_choice.lower() =='y':
                path,inc,exp,sav = show_total_chart(df,year, save_pdf=True)
                if path:
                    downlode_pdf_report(path,year,inc,exp,sav)
            
            pass
        elif choice=='4': #logout
            print("\n✅ Back to main menu\n")
            break
        else:
            print("❌ Invalid entry.Try again!\n")

    return

if __name__=="__main__":
    generate_analytics('1')
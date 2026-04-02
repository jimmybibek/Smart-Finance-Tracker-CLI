import streamlit as st
import sqlite3
import bcrypt
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
from fpdf import FPDF

from src.database_connection import initialize_db, get_connection

st.set_page_config(page_title="Finance Tracker Pro", page_icon="💰", layout="centered")

initialize_db()


if 'logged_in_user' not in st.session_state:
    st.session_state['logged_in_user'] = None
    st.session_state['user_name'] = None

       
def verify_login(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT user_id, user_type, name, password_hash FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        stored_hash = user[3]
        if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
            return user 
    return None

def register_new_user(user_type, name, username, email, phone, password):
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt(rounds=12)
    hashed_password = bcrypt.hashpw(password_bytes, salt)
    
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO users (user_type, name, username, email, phone, password_hash)
            VALUES (?, ?, ?, ?, ?, ?);
        ''', (user_type, name, username, email, phone, hashed_password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False 
    finally:
        conn.close()

def add_transaction_db(user_id, trans_type, category, amount, date_str):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO transactions (user_id, type, category, amount, date)
            VALUES (?, ?, ?, ?, ?);
        ''', (user_id, trans_type, category, amount, date_str))
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Database Error: {e}")
        return False
    finally:
        conn.close()

def generate_pdf_report(year, income, expense, savings, fig):
    report_folder = "resource"
    if not os.path.exists(report_folder):
        os.makedirs(report_folder)
        
    
    chart_path = os.path.join(report_folder, 'chart.png')
    fig.savefig(chart_path)
    
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', size=16)

    pdf.cell(200, 10, txt=f"Financial Report - {year}", ln=True, align='C') 
    pdf.ln(10)

    pdf.set_font('Arial', size=12)
    pdf.cell(200, 10, txt=f"Total Income - Rs. {income:,.2f}", ln=True)
    pdf.cell(200, 10, txt=f"Total Expense - Rs. {expense:,.2f}", ln=True)
    pdf.cell(200, 10, txt=f"Net Savings - Rs. {savings:,.2f}", ln=True)
    pdf.ln(10)

    pdf.image(chart_path, x=5, y=60, w=200)

    pdf_output_path = os.path.join(report_folder, f'report_{year}.pdf')
    pdf.output(pdf_output_path)
    
    return pdf_output_path         



if st.session_state['logged_in_user'] is None:
    st.title("🏦 Welcome to Finance Tracker Pro")
    st.write("Please log in or create an account to manage your finances.")
    
    
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
    
    # LOGIN TAB
    with tab1:
        st.subheader("Login to your account")
        log_username = st.text_input("Username", key="log_user")
        log_password = st.text_input("Password", type="password", key="log_pass") # Masks password!
        
        if st.button("Login", use_container_width=True):
            user = verify_login(log_username, log_password)
            if user:
                st.session_state['logged_in_user'] = user[0]
                st.session_state['user_name'] = user[2]
                st.success("Login Successful!")
                st.rerun() 
            else:
                st.error("❌ Invalid Username or Password.")
                
    # REGISTER TAB
    with tab2:
        st.subheader("Create a new account")
        reg_type = st.selectbox("Account Type", ["Person", "Company"])
        reg_name = st.text_input("Full Name / Company Name")
        reg_username = st.text_input("Choose a Username")
        reg_email = st.text_input("Email Address")
        reg_phone = st.text_input("Phone Number")
        reg_pass = st.text_input("Password", type="password", key="reg_pass")
        reg_confirm = st.text_input("Confirm Password", type="password", key="reg_confirm")
        
        if st.button("Register", use_container_width=True):
            if reg_pass != reg_confirm:
                st.error("❌ Passwords do not match!")
            elif len(reg_username) == 0 or len(reg_pass) == 0:
                st.error("❌ Username and Password are required!")
            else:
                success = register_new_user(reg_type, reg_name, reg_username, reg_email, reg_phone, reg_pass)
                if success:
                    st.success("✅ Account created successfully! Please switch to the Login tab.")
                else:
                    st.error("❌ Username already exists. Please choose a different one.")

# after login
else:
    st.sidebar.title(f"Welcome, {st.session_state['user_name']} 👋")
    
    menu_selection = st.sidebar.radio("Navigate Dashboard:", 
                                      ["➕ Add Transaction", "📜 View History", "📊 Analytics & Reports"])
    
    st.sidebar.markdown("---") 
    
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state['logged_in_user'] = None
        st.session_state['user_name'] = None
        st.rerun()
        
        
    # MAIN DASHBOARD AREA 
    # Add Transaction
    if menu_selection == "➕ Add Transaction":
        st.title("➕ Add New Transaction")
        
        with st.form("transaction_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                trans_type = st.selectbox("Transaction Type", ["Income", "Expense"])
                amount = st.number_input("Amount (₹)", min_value=1.0, format="%.2f")
            
            with col2:
                category = st.text_input("Category (e.g., Salary, Rent, Food)")
                trans_date = st.date_input("Date") 
            
            submit_button = st.form_submit_button("Save Transaction", type="primary")
            
            if submit_button:
                if not category.strip():
                    st.error("❌ Please enter a category.")
                else:
                    date_str = trans_date.strftime("%Y-%m-%d")
                    
                    success = add_transaction_db(
                        st.session_state['logged_in_user'], 
                        trans_type, 
                        category.title(), 
                        amount, 
                        date_str
                    )
                    
                    if success:
                        st.success(f"✅ {trans_type} of ₹{amount} saved successfully under '{category.title()}'!")
                        
    # View History
    elif menu_selection == "📜 View History":
        st.title("📜 Transaction History")
        
        conn = get_connection()
        query = '''
            SELECT date as Date, type as Type, category as Category, amount as Amount 
            FROM transactions 
            WHERE user_id = ? 
            ORDER BY date DESC
        '''
        df = pd.read_sql_query(query, conn, params=(st.session_state['logged_in_user'],))
        conn.close()
        
        if df.empty:
            st.info("No transactions found yet. Go to 'Add Transaction' to get started! 🚫")
        else:
            df['Date'] = pd.to_datetime(df['Date'])
            
            available_years = ["All"] + sorted(df['Date'].dt.year.unique().tolist(), reverse=True)
            
            col1, col2 = st.columns([1, 3]) 
            with col1:
                selected_year = st.selectbox("Filter by Year:", available_years)
                
            if selected_year != "All":
                display_df = df[df['Date'].dt.year == selected_year]
            else:
                display_df = df
                
            display_df['Date'] = display_df['Date'].dt.strftime('%Y-%m-%d')
            
            st.dataframe(
                display_df, 
                use_container_width=True, 
                hide_index=True 
            )
        
    # Analytics & Reports
    elif menu_selection == "📊 Analytics & Reports":
        st.title("📊 Financial Analytics")
        
        conn = get_connection()
        query = "SELECT date, type, category, amount FROM transactions WHERE user_id = ?"
        df = pd.read_sql_query(query, conn, params=(st.session_state['logged_in_user'],))
        conn.close()

        if df.empty:
            st.warning("Not enough data to generate charts. Please add some transactions first!")
        else:
            df['date'] = pd.to_datetime(df['date'])
            
            available_years = sorted(df['date'].dt.year.unique().tolist(), reverse=True)
            selected_year = st.selectbox("Select Year for Analysis:", available_years)
            
            df_year = df[df['date'].dt.year == selected_year]
            
            if df_year.empty:
                st.info(f"No transactions found for {selected_year}.")
            else:
                overview_tab, income_tab, expense_tab = st.tabs(["🎯 Full Overview", "📈 Income Only", "📉 Expense Only"])
                
                with overview_tab:
                    st.subheader(f"Total Financial Breakdown ({selected_year})")
                    
                    pivot_df = df_year.pivot_table(index=df_year['date'].dt.month, columns='type', values='amount', aggfunc='sum').fillna(0)
                    pivot_df = pivot_df.reindex(range(1, 13), fill_value=0)
                    
                    if 'Income' not in pivot_df.columns: pivot_df['Income'] = 0
                    if 'Expense' not in pivot_df.columns: pivot_df['Expense'] = 0
                    pivot_df['Savings'] = pivot_df['Income'] - pivot_df['Expense']
                    
                    total_income = pivot_df['Income'].sum()
                    total_expense = pivot_df['Expense'].sum()
                    total_savings = total_income - total_expense
                    
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Total Income 📈", f"₹{total_income:,.2f}")
                    col2.metric("Total Expense 📉", f"₹{total_expense:,.2f}")
                    col3.metric("Net Savings 💰", f"₹{total_savings:,.2f}")
                    
                    st.markdown("---")
                    
                    months = ['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
                    x = np.arange(len(months))
                    width = 0.25
                    
                    fig, ax = plt.subplots(figsize=(10, 5))
                    ax.bar(x - width, pivot_df['Income'], width, label='Income', color='#2ca02c')
                    ax.bar(x, pivot_df['Expense'], width, label='Expense', color='#d62728')
                    ax.bar(x + width, pivot_df['Savings'], width, label='Savings', color='#1f77b4')
                    
                    ax.set_xlabel('Month')
                    ax.set_ylabel('Amount (₹)')
                    ax.set_xticks(x)
                    ax.set_xticklabels(months)
                    ax.legend()
                    ax.grid(axis='y', linestyle='--', alpha=0.5)
                    st.pyplot(fig)
                    
                    st.markdown("---")
                    
                    pdf_path = generate_pdf_report(selected_year, total_income, total_expense, total_savings, fig)
                    
                    with open(pdf_path, "rb") as pdf_file:
                        pdf_bytes = pdf_file.read()

                    st.download_button(
                        label="📄 Download Full PDF Report",
                        data=pdf_bytes,
                        file_name=f"SmartFinance_Report_{selected_year}.pdf",
                        mime='application/pdf',
                        type="primary",
                        use_container_width=True
                    )

                def render_type_analysis(transaction_type, color_bar, color_line):
                    st.subheader(f"{transaction_type} History ({selected_year})")
                    
                    
                    df_filtered = df_year[df_year['type'] == transaction_type]
                    
                    if df_filtered.empty:
                        st.info(f"No {transaction_type} data found for {selected_year}.")
                        return

                    
                    st.dataframe(
                        df_filtered[['date', 'category', 'amount']].assign(date=df_filtered['date'].dt.strftime('%Y-%m-%d')),
                        use_container_width=True, hide_index=True
                    )
                    
                    st.markdown("---")
                    
                    monthly_data = df_filtered.set_index('date').resample('ME')['amount'].sum()
                    full_range = pd.date_range(start=f'{selected_year}-01-01', end=f'{selected_year}-12-31', freq='ME')
                    monthly_data = monthly_data.reindex(full_range, fill_value=0)

                    months_labels = monthly_data.index.strftime('%b')
                    values = monthly_data.values

                    fig2, ax2 = plt.subplots(figsize=(10, 5))
                    ax2.bar(months_labels, values, color=color_bar, label='Volume', alpha=0.7)
                    ax2.plot(months_labels, values, marker='o', linestyle='-', color=color_line, label='Trend', linewidth=2)
                    
                    ax2.set_title(f"{transaction_type} Monthly Trend - {selected_year}")
                    ax2.set_xlabel('Month')
                    ax2.set_ylabel('Amount (₹)')
                    ax2.grid(axis='y', linestyle='--', alpha=0.7)
                    ax2.legend()
                    st.pyplot(fig2)

                # INCOME ONLY
                with income_tab:
                    render_type_analysis('Income', 'skyblue', 'blue')

                # EXPENSE ONLY
                with expense_tab:
                    render_type_analysis('Expense', 'lightcoral', 'darkred')
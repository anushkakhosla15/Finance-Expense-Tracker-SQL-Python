import streamlit as st
import pandas as pd
import plotly.express as px
import mysql.connector
from mysql.connector import Error
from datetime import date

# ==========================================================
# DATABASE CONFIGURATION
# ==========================================================
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Akhsuna@51",  # change if needed
    "database": "finance_tracker",
    "port": 3306,
}

def create_connection():
    try:
        conn = mysql.connector.connect(
            **DB_CONFIG, auth_plugin="mysql_native_password"
        )
        return conn
    except Error:
        return None


def fetch_df(query, params=None):
    conn = create_connection()
    if not conn:
        return pd.DataFrame()
    try:
        df = pd.read_sql(query, conn, params=params)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df


def execute_sql(query, params=None):
    conn = create_connection()
    if not conn:
        return False
    try:
        cur = conn.cursor()
        cur.execute(query, params or ())
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Error:
        return False


# ==========================================================
# THEME & PAGE SETTINGS
# ==========================================================
st.set_page_config(page_title="💼 Finance Manager", layout="wide")

if "theme" not in st.session_state:
    st.session_state.theme = "Light"

# Header bar with theme switch
col1, col2, col3 = st.columns([1, 8, 1])
with col1:
    st.write("")
with col2:
    st.markdown("<h1 style='margin:0; text-align:center;'>💰 Smart Finance Manager</h1>", unsafe_allow_html=True)
with col3:
    if st.session_state.theme == "Light":
        if st.button("🌙", help="Switch to Dark Mode"):
            st.session_state.theme = "Dark"
            st.rerun()
    else:
        if st.button("☀️", help="Switch to Light Mode"):
            st.session_state.theme = "Light"
            st.rerun()

# Theme colors
if st.session_state.theme == "Dark":
    BG = "#0f172a"
    CARD = "#1e293b"
    TEXT = "#e2e8f0"
    PLOTLY_TEMPLATE = "plotly_dark"
else:
    BG = "#f8fafc"
    CARD = "#ffffff"
    TEXT = "#0f1720"
    PLOTLY_TEMPLATE = "plotly_white"

# Global CSS for better visuals
st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {BG};
        color: {TEXT};
        font-family: 'Inter', sans-serif;
    }}
    .card {{
        background: {CARD};
        padding: 24px;
        border-radius: 20px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        transition: all 0.3s ease;
    }}
    .card:hover {{
        transform: translateY(-3px);
        box-shadow: 0 4px 16px rgba(0,0,0,0.15);
    }}
    h2,h3,h4,h5 {{
        color: {TEXT};
        font-weight: 600;
    }}
    .metric {{
        font-size: 32px;
        font-weight: 700;
    }}
    .sidebar .sidebar-content {{
        background-color: {CARD};
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Helper to style figures
def style_fig(fig):
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font=dict(color=TEXT),
        legend=dict(font=dict(color=TEXT)),
        margin=dict(t=40, b=40, l=40, r=40),
    )
    fig.update_xaxes(color=TEXT)
    fig.update_yaxes(color=TEXT)
    return fig

# ==========================================================
# SIDEBAR NAVIGATION
# ==========================================================
menu = st.sidebar.radio(
    "📋 Navigation",
    [
        "🏠 Dashboard",
        "👤 Users",
        "📂 Categories",
        "💸 Transactions",
        "📈 Income",
        "📉 Expenses",
        "🎯 Budget",
        "🏦 EMI / Loans",
        "💼 Investment",
        "➕ Add Record",
    ],
    label_visibility="collapsed",
)

# ==========================================================
# DASHBOARD
# ==========================================================
if "Dashboard" in menu:
    st.markdown("## 📊 Financial Overview")

    df_tr = fetch_df("""
        SELECT t.*, u.name AS user_name, c.name AS category_name
        FROM `transaction` t
        LEFT JOIN `user` u ON t.user_id=u.user_id
        LEFT JOIN category c ON t.category_id=c.category_id
        ORDER BY date DESC
    """)

    if df_tr.empty:
        st.info("No transactions yet. Add records to see insights.")
    else:
        income_sum = df_tr[df_tr.type == "Income"].amount.sum()
        expense_sum = df_tr[df_tr.type == "Expense"].amount.sum()
        bal = income_sum - expense_sum

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"<div class='card'><h4>Total Income</h4><div class='metric' style='color:lightgreen;'>₹{income_sum:,.2f}</div></div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<div class='card'><h4>Total Expense</h4><div class='metric' style='color:#ef4444;'>₹{expense_sum:,.2f}</div></div>", unsafe_allow_html=True)
        with col3:
            st.markdown(f"<div class='card'><h4>Balance</h4><div class='metric' style='color:#38bdf8;'>₹{bal:,.2f}</div></div>", unsafe_allow_html=True)

        st.markdown("---")

        # Expense by Category
        exp_df = df_tr[df_tr.type == "Expense"]
        if not exp_df.empty:
            pie = exp_df.groupby("category_name", as_index=False).amount.sum()
            fig_pie = px.pie(
                pie,
                names="category_name",
                values="amount",
                title="Expenses by Category",
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            style_fig(fig_pie)
            st.plotly_chart(fig_pie, use_container_width=True)

        # Income vs Expense Trend
        df_tr["date"] = pd.to_datetime(df_tr["date"])
        trend = df_tr.groupby(["date", "type"])["amount"].sum().reset_index()
        if not trend.empty:
            fig_line = px.line(
                trend,
                x="date",
                y="amount",
                color="type",
                title="Income & Expense Over Time",
                markers=True,
                color_discrete_map={"Income": "#22c55e", "Expense": "#ef4444"},
            )
            style_fig(fig_line)
            st.plotly_chart(fig_line, use_container_width=True)

        # Savings gauge
        st.markdown("### 💰 Savings Health")
        fig_gauge = px.scatter(
            x=[0], y=[0],
            title=f"Savings: ₹{bal:,.2f} ({(bal/income_sum*100 if income_sum else 0):.1f}% retained)",
        )
        fig_gauge.update_traces(marker=dict(size=100, color="#38bdf8", opacity=0.5))
        style_fig(fig_gauge)
        st.plotly_chart(fig_gauge, use_container_width=True)

# ==========================================================
# OTHER PAGES
# ==========================================================
elif "Users" in menu:
    st.markdown("## 👤 Manage Users")
    df = fetch_df("SELECT * FROM user")
    st.dataframe(df, use_container_width=True)

    # --- Update/Delete for Users (added under your original code without changing structure)
    st.markdown("### ✏️ Update / Delete User")
    if not df.empty:
        user_choice = st.selectbox("Select User", df["user_id"].astype(str))
        colU, colD = st.columns(2)
        with colU:
            if st.button("Update User"):
                st.session_state["edit_user"] = int(user_choice)
                st.rerun()
        with colD:
            if st.button("Delete User"):
                execute_sql("DELETE FROM user WHERE user_id=%s", (user_choice,))
                st.success("✅ User deleted!")
                st.experimental_rerun()

    if "edit_user" in st.session_state:
        eid = st.session_state["edit_user"]
        row = df[df.user_id == eid].iloc[0]

        st.markdown("### 📝 Edit User")
        name = st.text_input("Name", row["name"])
        email = st.text_input("Email", row["email"])
        password = st.text_input("Password", row["password"])
        if st.button("Save User Changes"):
            execute_sql(
                "UPDATE user SET name=%s, email=%s, password=%s WHERE user_id=%s",
                (name, email, password, eid)
            )
            st.success("✅ Updated!")
            del st.session_state["edit_user"]
            st.experimental_rerun()

elif "Categories" in menu:
    st.markdown("## 📂 Manage Categories")
    df = fetch_df("SELECT * FROM category")
    st.dataframe(df, use_container_width=True)

    # --- Update/Delete for Categories
    st.markdown("### ✏️ Update / Delete Category")
    if not df.empty:
        cat_choice = st.selectbox("Select Category", df["category_id"].astype(str))
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Update Category"):
                st.session_state["edit_cat"] = int(cat_choice)
                st.rerun()
        with c2:
            if st.button("Delete Category"):
                execute_sql("DELETE FROM category WHERE category_id=%s", (cat_choice,))
                st.success("✅ Category deleted!")
                st.experimental_rerun()

    if "edit_cat" in st.session_state:
        eid = st.session_state["edit_cat"]
        row = df[df.category_id == eid].iloc[0]
        st.markdown("### 📝 Edit Category")
        name = st.text_input("Name", row["name"])
        desc = st.text_area("Description", row.get("description", ""))
        if st.button("Save Category Changes"):
            execute_sql(
                "UPDATE category SET name=%s, description=%s WHERE category_id=%s",
                (name, desc, eid)
            )
            st.success("✅ Updated!")
            del st.session_state["edit_cat"]
            st.experimental_rerun()

elif "Transactions" in menu:
    st.markdown("## 💸 Transactions")
    df = fetch_df("SELECT * FROM transaction ORDER BY date DESC")
    st.dataframe(df, use_container_width=True)

    # --- Update/Delete for Transactions
    st.markdown("### ✏️ Update / Delete Transaction")
    if not df.empty:
        tr_choice = st.selectbox("Select Transaction", df["transaction_id"].astype(str))
        t1, t2 = st.columns(2)
        with t1:
            if st.button("Update Transaction"):
                st.session_state["edit_tr"] = int(tr_choice)
                st.rerun()
        with t2:
            if st.button("Delete Transaction"):
                execute_sql("DELETE FROM transaction WHERE transaction_id=%s", (tr_choice,))
                st.success("✅ Transaction deleted!")
                st.experimental_rerun()

    if "edit_tr" in st.session_state:
        eid = st.session_state["edit_tr"]
        row = df[df.transaction_id == eid].iloc[0]
        st.markdown("### 📝 Edit Transaction")
        amt = st.number_input("Amount", value=float(row["amount"]))
        note_tr = st.text_area("Note", row.get("note", ""))
        date_tr = st.date_input("Date", pd.to_datetime(row["date"]))
        if st.button("Save Transaction Changes"):
            execute_sql(
                "UPDATE transaction SET amount=%s, note=%s, date=%s WHERE transaction_id=%s",
                (amt, note_tr, date_tr, eid)
            )
            st.success("✅ Updated!")
            del st.session_state["edit_tr"]
            st.experimental_rerun()

elif "Income" in menu:
    st.markdown("## 📈 Income Overview")
    df = fetch_df("SELECT * FROM income ORDER BY date DESC")
    if not df.empty:
        fig = px.bar(df, x="source", y="amount", title="Income by Source", color="amount")
        style_fig(fig)
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True)

    # --- Update/Delete for Income
    st.markdown("### ✏️ Update / Delete Income")
    if not df.empty:
        inc_choice = st.selectbox("Select Income", df["income_id"].astype(str))
        i1, i2 = st.columns(2)
        with i1:
            if st.button("Update Income"):
                st.session_state["edit_inc"] = int(inc_choice)
                st.rerun()
        with i2:
            if st.button("Delete Income"):
                execute_sql("DELETE FROM income WHERE income_id=%s", (inc_choice,))
                st.success("✅ Income deleted!")
                st.experimental_rerun()

    if "edit_inc" in st.session_state:
        eid = st.session_state["edit_inc"]
        row = df[df.income_id == eid].iloc[0]
        st.markdown("### 📝 Edit Income")
        src = st.text_input("Source", row.get("source", ""))
        amt = st.number_input("Amount", value=float(row.get("amount", 0)))
        note = st.text_area("Note", row.get("note", ""))
        date_inc = st.date_input("Date", pd.to_datetime(row["date"]))
        if st.button("Save Income Changes"):
            execute_sql(
                "UPDATE income SET source=%s, amount=%s, date=%s, note=%s WHERE income_id=%s",
                (src, amt, date_inc, note, eid)
            )
            st.success("✅ Updated!")
            del st.session_state["edit_inc"]
            st.experimental_rerun()

elif "Expenses" in menu:
    st.markdown("## 📉 Expense Overview")
    df = fetch_df("SELECT * FROM expenses ORDER BY date DESC")
    if not df.empty:
        fig = px.bar(df, x="expense_name", y="amount", title="Expenses Breakdown", color="amount")
        style_fig(fig)
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True)

    # --- Update/Delete for Expenses
    st.markdown("### ✏️ Update / Delete Expense")
    if not df.empty:
        exp_choice = st.selectbox("Select Expense", df["expense_id"].astype(str))
        e1, e2 = st.columns(2)
        with e1:
            if st.button("Update Expense"):
                st.session_state["edit_exp"] = int(exp_choice)
                st.rerun()
        with e2:
            if st.button("Delete Expense"):
                execute_sql("DELETE FROM expenses WHERE expense_id=%s", (exp_choice,))
                st.success("✅ Expense deleted!")
                st.experimental_rerun()

    if "edit_exp" in st.session_state:
        eid = st.session_state["edit_exp"]
        row = df[df.expense_id == eid].iloc[0]
        st.markdown("### 📝 Edit Expense")
        ename = st.text_input("Expense Name", row.get("expense_name", ""))
        amt = st.number_input("Amount", value=float(row.get("amount", 0)))
        pay = st.selectbox("Payment Method", ["Cash","Card","UPI","NetBanking"], index=0)
        note = st.text_area("Note", row.get("note", ""))
        date_exp = st.date_input("Date", pd.to_datetime(row["date"]))
        if st.button("Save Expense Changes"):
            execute_sql(
                "UPDATE expenses SET expense_name=%s, amount=%s, payment_method=%s, date=%s, note=%s WHERE expense_id=%s",
                (ename, amt, pay, date_exp, note, eid)
            )
            st.success("✅ Updated!")
            del st.session_state["edit_exp"]
            st.experimental_rerun()

elif "Budget" in menu:
    st.markdown("## 🎯 Budgets")
    st.dataframe(fetch_df("SELECT * FROM budget"), use_container_width=True)

    # --- Update/Delete for Budget
    df = fetch_df("SELECT * FROM budget")
    st.markdown("### ✏️ Update / Delete Budget")
    if not df.empty:
        bud_choice = st.selectbox("Select Budget", df["budget_id"].astype(str))
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Update Budget"):
                st.session_state["edit_bud"] = int(bud_choice)
                st.rerun()
        with b2:
            if st.button("Delete Budget"):
                execute_sql("DELETE FROM budget WHERE budget_id=%s", (bud_choice,))
                st.success("✅ Budget deleted!")
                st.experimental_rerun()

    if "edit_bud" in st.session_state:
        eid = st.session_state["edit_bud"]
        row = df[df.budget_id == eid].iloc[0]
        st.markdown("### 📝 Edit Budget")
        month = st.text_input("Month (YYYY-MM)", row.get("month", ""))
        limit_amt = st.number_input("Limit Amount", value=float(row.get("limit_amount", 0)))
        if st.button("Save Budget Changes"):
            execute_sql(
                "UPDATE budget SET month=%s, limit_amount=%s WHERE budget_id=%s",
                (month, limit_amt, eid)
            )
            st.success("✅ Updated!")
            del st.session_state["edit_bud"]
            st.experimental_rerun()

elif "Loans" in menu or "EMI" in menu:
    st.markdown("## 🏦 EMI / Loans")
    df = fetch_df("SELECT * FROM emi ORDER BY next_due_date")
    st.dataframe(df, use_container_width=True)

    # --- Update/Delete for EMI
    st.markdown("### ✏️ Update / Delete EMI")
    if not df.empty:
        emi_choice = st.selectbox("Select EMI", df["emi_id"].astype(str))
        m1, m2 = st.columns(2)
        with m1:
            if st.button("Update EMI"):
                st.session_state["edit_emi"] = int(emi_choice)
                st.rerun()
        with m2:
            if st.button("Delete EMI"):
                execute_sql("DELETE FROM emi WHERE emi_id=%s", (emi_choice,))
                st.success("✅ EMI deleted!")
                st.experimental_rerun()

    if "edit_emi" in st.session_state:
        eid = st.session_state["edit_emi"]
        row = df[df.emi_id == eid].iloc[0]
        st.markdown("### 📝 Edit EMI")
        loan = st.text_input("Loan Name", row.get("loan_name", ""))
        principal = st.number_input("Principal", value=float(row.get("principal_amount", 0)))
        emi_amt = st.number_input("EMI Amount", value=float(row.get("emi_amount", 0)))
        rate = st.number_input("Interest Rate (%)", value=float(row.get("interest_rate", 0)))
        total_inst = st.number_input("Total Installments", value=int(row.get("total_installments", 0)))
        paid_inst = st.number_input("Paid Installments", value=int(row.get("paid_installments", 0)))
        due_date = st.date_input("Next Due Date", pd.to_datetime(row.get("next_due_date", date.today())))
        if st.button("Save EMI Changes"):
            execute_sql(
                "UPDATE emi SET loan_name=%s, principal_amount=%s, emi_amount=%s, interest_rate=%s, total_installments=%s, paid_installments=%s, next_due_date=%s WHERE emi_id=%s",
                (loan, principal, emi_amt, rate, total_inst, paid_inst, due_date, eid)
            )
            st.success("✅ Updated!")
            del st.session_state["edit_emi"]
            st.experimental_rerun()

elif "Investment" in menu:
    st.markdown("## 💼 Investments")
    df = fetch_df("SELECT * FROM investment ORDER BY date_of_investment DESC")
    if not df.empty:
        fig = px.scatter(df, x="date_of_investment", y="current_value", color="investment_type", title="Investment Value Over Time")
        style_fig(fig)
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True)

    # --- Update/Delete for Investments
    st.markdown("### ✏️ Update / Delete Investment")
    if not df.empty:
        inv_choice = st.selectbox("Select Investment", df["investment_id"].astype(str))
        iv1, iv2 = st.columns(2)
        with iv1:
            if st.button("Update Investment"):
                st.session_state["edit_inv"] = int(inv_choice)
                st.rerun()
        with iv2:
            if st.button("Delete Investment"):
                execute_sql("DELETE FROM investment WHERE investment_id=%s", (inv_choice,))
                st.success("✅ Investment deleted!")
                st.experimental_rerun()

    if "edit_inv" in st.session_state:
        eid = st.session_state["edit_inv"]
        row = df[df.investment_id == eid].iloc[0]
        st.markdown("### 📝 Edit Investment")
        itype = st.text_input("Investment Type", row.get("investment_type", ""))
        amt_inv = st.number_input("Amount Invested", value=float(row.get("amount_invested", 0)))
        curr = st.number_input("Current Value", value=float(row.get("current_value", 0)))
        date_inv = st.date_input("Date of Investment", pd.to_datetime(row.get("date_of_investment", date.today())))
        note = st.text_area("Note", row.get("note", ""))
        if st.button("Save Investment Changes"):
            execute_sql(
                "UPDATE investment SET investment_type=%s, amount_invested=%s, current_value=%s, date_of_investment=%s, note=%s WHERE investment_id=%s",
                (itype, amt_inv, curr, date_inv, note, eid)
            )
            st.success("✅ Updated!")
            del st.session_state["edit_inv"]
            st.experimental_rerun()


# ==========================================================
# ADD RECORD PAGE (ALL FIXES)
# ==========================================================
elif "Add Record" in menu:
    st.markdown("## ➕ Add Records for All Tables")
    st.info("Add new entries to Users, Categories, Transactions, Income, Expenses, Budget, EMI, and Investment.")

    users = fetch_df("SELECT user_id,name FROM user")
    cats = fetch_df("SELECT category_id,name FROM category")

    # 👤 USER
    with st.expander("👤 Add User"):
        name = st.text_input("Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.button("Add User"):
            execute_sql("INSERT INTO user (name,email,password) VALUES (%s,%s,%s)", (name,email,password))
            st.success("✅ User added successfully!")

    # 📂 CATEGORY
    with st.expander("📂 Add Category"):
        cname = st.text_input("Category Name")
        cdesc = st.text_area("Description", key="desc_category")
        if st.button("Add Category"):
            execute_sql("INSERT INTO category (name,description) VALUES (%s,%s)", (cname,cdesc))
            st.success("✅ Category added successfully!")

    # 💸 TRANSACTION
    with st.expander("💸 Add Transaction"):
        user_tr = st.selectbox("User", users["name"] if not users.empty else [], key="user_tr")
        cat_tr = st.selectbox("Category", cats["name"] if not cats.empty else [], key="cat_tr")
        ttype = st.selectbox("Type", ["Income","Expense"], key="type_tr")
        amt_tr = st.number_input("Amount", min_value=0.0, step=10.0, key="amt_tr")
        note_tr = st.text_area("Note", key="note_tr")
        date_tr = st.date_input("Date", value=date.today(), key="date_tr")
        if st.button("Add Transaction", key="add_tr"):
            uid = int(users[users.name==user_tr].user_id.values[0])
            cid = int(cats[cats.name==cat_tr].category_id.values[0])
            execute_sql("INSERT INTO transaction (user_id,category_id,type,amount,date,note) VALUES (%s,%s,%s,%s,%s,%s)",
                        (uid,cid,ttype,amt_tr,date_tr,note_tr))
            st.success("✅ Transaction added successfully!")

    # 📈 INCOME
    with st.expander("📈 Add Income"):
        user_inc = st.selectbox("User (Income)", users["name"] if not users.empty else [], key="user_inc")
        cat_inc = st.selectbox("Category (Income)", cats["name"] if not cats.empty else [], key="cat_inc")
        src = st.text_input("Source", key="src_inc")
        amt_inc = st.number_input("Amount (₹)", min_value=0.0, step=10.0, key="amt_inc")
        note_inc = st.text_area("Note", key="note_inc")
        date_inc = st.date_input("Date", value=date.today(), key="date_inc")
        if st.button("Add Income", key="add_inc"):
            uid = int(users[users.name==user_inc].user_id.values[0])
            cid = int(cats[cats.name==cat_inc].category_id.values[0])
            execute_sql("INSERT INTO income (user_id,category_id,source,amount,date,note) VALUES (%s,%s,%s,%s,%s,%s)",
                        (uid,cid,src,amt_inc,date_inc,note_inc))
            st.success("✅ Income added successfully!")

    # 📉 EXPENSE
    with st.expander("📉 Add Expense"):
        user_exp = st.selectbox("User (Expense)", users["name"] if not users.empty else [], key="user_exp")
        cat_exp = st.selectbox("Category (Expense)", cats["name"] if not cats.empty else [], key="cat_exp")
        ename = st.text_input("Expense Name", key="ename_exp")
        amt_exp = st.number_input("Amount (₹)", min_value=0.0, step=10.0, key="amt_exp")
        pay = st.selectbox("Payment Method", ["Cash","Card","UPI","NetBanking"], key="pay_exp")
        note_exp = st.text_area("Note", key="note_exp")
        date_exp = st.date_input("Date", value=date.today(), key="date_exp")
        if st.button("Add Expense", key="add_exp"):
            uid = int(users[users.name==user_exp].user_id.values[0])
            cid = int(cats[cats.name==cat_exp].category_id.values[0])
            execute_sql("INSERT INTO expenses (user_id,category_id,expense_name,amount,payment_method,date,note) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                        (uid,cid,ename,amt_exp,pay,date_exp,note_exp))
            st.success("✅ Expense added successfully!")

    # 🎯 BUDGET
    with st.expander("🎯 Add Budget"):
        user_bud = st.selectbox("User (Budget)", users["name"] if not users.empty else [], key="user_bud")
        cat_bud = st.selectbox("Category (Budget)", cats["name"] if not cats.empty else [], key="cat_bud")
        month = st.text_input("Month (YYYY-MM)", key="month_bud")
        limit_amt = st.number_input("Limit Amount", min_value=0.0, step=100.0, key="limit_bud")
        if st.button("Add Budget", key="add_bud"):
            uid = int(users[users.name==user_bud].user_id.values[0])
            cid = int(cats[cats.name==cat_bud].category_id.values[0])
            execute_sql("INSERT INTO budget (user_id,category_id,month,limit_amount) VALUES (%s,%s,%s,%s)",
                        (uid,cid,month,limit_amt))
            st.success("✅ Budget added successfully!")

    # 🏦 EMI / LOAN
    with st.expander("🏦 Add EMI / Loan"):
        user_emi = st.selectbox("User (EMI)", users["name"] if not users.empty else [], key="user_emi")
        loan = st.text_input("Loan Name", key="loan_emi")
        principal = st.number_input("Principal", min_value=0.0, step=100.0, key="principal_emi")
        emi_amt = st.number_input("EMI Amount", min_value=0.0, step=10.0, key="emi_amt")
        rate = st.number_input("Interest Rate (%)", min_value=0.0, step=0.1, key="rate_emi")
        total_inst = st.number_input("Total Installments", min_value=1, step=1, key="total_emi")
        paid_inst = st.number_input("Paid Installments", min_value=0, step=1, key="paid_emi")
        due_date = st.date_input("Next Due Date", value=date.today(), key="date_emi")
        if st.button("Add EMI", key="add_emi"):
            uid = int(users[users.name==user_emi].user_id.values[0])
            execute_sql("INSERT INTO emi (user_id,loan_name,principal_amount,emi_amount,interest_rate,total_installments,paid_installments,next_due_date) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                        (uid,loan,principal,emi_amt,rate,total_inst,paid_inst,due_date))
            st.success("✅ EMI added successfully!")

    # 💼 INVESTMENT
    with st.expander("💼 Add Investment"):
        user_inv = st.selectbox("User (Investment)", users["name"] if not users.empty else [], key="user_inv")
        cat_inv = st.selectbox("Category (Investment)", cats["name"] if not cats.empty else [], key="cat_inv")
        itype = st.text_input("Investment Type", key="itype_inv")
        amt_inv = st.number_input("Amount Invested", min_value=0.0, step=10.0, key="amt_inv")
        curr = st.number_input("Current Value", min_value=0.0, step=10.0, key="curr_inv")
        date_inv = st.date_input("Date of Investment", value=date.today(), key="date_inv")
        note_inv = st.text_area("Note", key="note_inv")
        if st.button("Add Investment", key="add_inv"):
            uid = int(users[users.name==user_inv].user_id.values[0])
            cid = int(cats[cats.name==cat_inv].category_id.values[0])
            execute_sql("INSERT INTO investment (user_id,category_id,investment_type,amount_invested,current_value,date_of_investment,note) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                        (uid,cid,itype,amt_inv,curr,date_inv,note_inv))
            st.success("✅ Investment added successfully!")


# End of file

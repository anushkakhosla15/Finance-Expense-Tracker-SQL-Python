import mysql.connector

from mysql.connector import Error

def create_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",  
            password="Akhsuna@51",  
            database="finance_tracker",
            port=3306
        )

        if connection.is_connected():
            print(" Successfully connected to MySQL Database")
            return connection

    except Error as e:
        print(" Error while connecting to MySQL:", e)
        return None


# ✅ Run the connection test
create_connection()


# crud 

def add_user(name, email, password):
    conn = create_connection()
    if not conn: return
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO user (name, email, password) VALUES (%s, %s, %s)",
                        (name, email, password))
            conn.commit()
            print(f"✅ User '{name}' added successfully")
    except Error as e:
        print("❌ Error adding user:", e)
    finally:
        conn.close()
    
add_user("Aarav Sharma", "aarav@gmail.com", "pass123")

def get_users(user_id=None):
    conn = create_connection()
    if not conn: return []
    try:
        with conn.cursor(dictionary=True) as cur:
            if user_id:
                cur.execute("SELECT * FROM user WHERE user_id = %s", (user_id,))
                return cur.fetchone()
            else:
                cur.execute("SELECT * FROM user")
                return cur.fetchall()
    except Error as e:
        print("❌ Error fetching users:", e)
        return []
    finally:
        conn.close()


def update_user(user_id, name=None, email=None, password=None):
    conn = create_connection()
    if not conn or not any([name, email, password]): return False
    fields, values = [], []
    for f, v in [("name", name), ("email", email), ("password", password)]:
        if v:
            fields.append(f"{f} = %s")
            values.append(v)
    values.append(user_id)
    try:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE user SET {', '.join(fields)} WHERE user_id = %s", tuple(values))
            conn.commit()
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error updating user:", e)
        return False
    finally:
        conn.close()


def delete_user(user_id):
    conn = create_connection()
    if not conn: return False
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM user WHERE user_id = %s", (user_id,))
            conn.commit()
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error deleting user:", e)
        return False
    finally:
        conn.close()



def add_category(name, description=None):
    conn = create_connection()
    if not conn: return
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO category (name, description) VALUES (%s, %s)", (name, description))
            conn.commit()
            print(f"✅ Category '{name}' added successfully")
    except Error as e:
        print("❌ Error adding category:", e)
    finally:
        conn.close()


def get_categories(category_id=None):
    conn = create_connection()
    if not conn: return []
    try:
        with conn.cursor(dictionary=True) as cur:
            if category_id:
                cur.execute("SELECT * FROM category WHERE category_id = %s", (category_id,))
                return cur.fetchone()
            else:
                cur.execute("SELECT * FROM category")
                return cur.fetchall()
    except Error as e:
        print("❌ Error fetching categories:", e)
        return []
    finally:
        conn.close()


def update_category(category_id, name=None, description=None):
    conn = create_connection()
    if not conn or not any([name, description]): return False
    fields, values = [], []
    for f, v in [("name", name), ("description", description)]:
        if v:
            fields.append(f"{f} = %s")
            values.append(v)
    values.append(category_id)
    try:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE category SET {', '.join(fields)} WHERE category_id = %s", tuple(values))
            conn.commit()
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error updating category:", e)
        return False
    finally:
        conn.close()


def delete_category(category_id):
    conn = create_connection()
    if not conn: return False
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM category WHERE category_id = %s", (category_id,))
            conn.commit()
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error deleting category:", e)
        return False
    finally:
        conn.close()


def add_transaction(user_id, category_id, type, amount, date, note=None, stock_amount=0.00):
    conn = create_connection()
    if not conn: return
    try:
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO transaction 
                (user_id, category_id, type, amount, stock_amount, date, note) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (user_id, category_id, type, amount, stock_amount, date, note))
            conn.commit()
            print("✅ Transaction added")
    except Error as e:
        print("❌ Error adding transaction:", e)
    finally:
        conn.close()

add_transaction(user_id=1, category_id=1, type="Expense", amount=500, date="2025-10-30", note="Dinner")

def get_transaction (transaction_id=None):
    conn = create_connection()
    if not conn: return []
    try:
        with conn.cursor(dictionary=True) as cur:
            if transaction_id:
                cur.execute("SELECT * FROM transaction WHERE transaction_id = %s", (transaction_id,))
                return cur.fetchone()
            else:
                cur.execute("SELECT * FROM transaction")
                return cur.fetchall()
    except Error as e:
        print("❌ Error fetching transaction:", e)
        return []
    finally:
        conn.close()

get_transaction(2)

def update_transaction(transaction_id, **fields):
    conn = create_connection()
    if not conn:
        return False
    try:
        updates, values = [], []
        for key, val in fields.items():
            if val is not None:
                updates.append(f"{key} = %s")
                values.append(val)
        if not updates:
            print("⚠️ No fields to update")
            return False
        values.append(transaction_id)
        with conn.cursor() as cur:
            cur.execute(f"UPDATE transactions SET {', '.join(updates)} WHERE transaction_id = %s", tuple(values))
            conn.commit()
            print("✅ Transaction updated")
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error updating transaction:", e)
        return False
    finally:
        conn.close()


def delete_transaction(transaction_id):
    conn = create_connection()
    if not conn:
        return False
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM transactions WHERE transaction_id = %s", (transaction_id,))
            conn.commit()
            print("🗑️ Transaction deleted")
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error deleting transaction:", e)
        return False
    finally:
        conn.close()



def add_budget(user_id, category_id, month, limit_amount):
    conn = create_connection()
    if not conn: return
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO budget (user_id, category_id, month, limit_amount) VALUES (%s, %s, %s, %s)",
                        (user_id, category_id, month, limit_amount))
            conn.commit()
            print("✅ Budget added")
    except Error as e:
        print("❌ Error adding budget:", e)
    finally:
        conn.close()

def get_budgets(budget_id=None):
    conn = create_connection()
    if not conn:
        return []
    try:
        with conn.cursor(dictionary=True) as cur:
            if budget_id:
                cur.execute("SELECT * FROM budget WHERE budget_id = %s", (budget_id,))
                return cur.fetchone()
            else:
                cur.execute("SELECT * FROM budget")
                return cur.fetchall()
    except Error as e:
        print("❌ Error fetching budgets:", e)
        return []
    finally:
        conn.close()


def update_budget(budget_id, **fields):
    conn = create_connection()
    if not conn:
        return False
    try:
        updates, values = [], []
        for k, v in fields.items():
            if v is not None:
                updates.append(f"{k} = %s")
                values.append(v)
        if not updates:
            return False
        values.append(budget_id)
        with conn.cursor() as cur:
            cur.execute(f"UPDATE budget SET {', '.join(updates)} WHERE budget_id = %s", tuple(values))
            conn.commit()
            print("✅ Budget updated successfully")
            return True
    except Error as e:
        print("❌ Error updating budget:", e)
        return False
    finally:
        conn.close()


def delete_budget(budget_id):
    conn = create_connection()
    if not conn:
        return False
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM budget WHERE budget_id = %s", (budget_id,))
            conn.commit()
            print("🗑️ Budget deleted successfully")
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error deleting budget:", e)
        return False
    finally:
        conn.close()


def add_emi(user_id, loan_name, principal, emi_amt, rate, total_installments, paid_installments, next_due):
    conn = create_connection()
    if not conn: return
    try:
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO emi 
                (user_id, loan_name, principal_amount, emi_amount, interest_rate, 
                total_installments, paid_installments, next_due_date)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                (user_id, loan_name, principal, emi_amt, rate, total_installments, paid_installments, next_due))
            conn.commit()
            print("✅ EMI record added")
    except Error as e:
        print("❌ Error adding EMI:", e)
    finally:
        conn.close()

def get_emi(emi_id=None):
    conn = create_connection()
    if not conn: return []
    try:
        with conn.cursor(dictionary=True) as cur:
            if emi_id:
                cur.execute("SELECT * FROM emi WHERE emi_id = %s", (emi_id,))
                return cur.fetchone()
            else:
                cur.execute("SELECT * FROM emi")
                return cur.fetchall()
    except Error as e:
        print("❌ Error fetching EMI records:", e)
        return []
    finally:
        conn.close()


def update_emi(emi_id, loan_name=None, principal=None, emi_amt=None, rate=None,
               total_installments=None, paid_installments=None, next_due=None):
    conn = create_connection()
    if not conn or not any([loan_name, principal, emi_amt, rate, total_installments, paid_installments, next_due]):
        return False
    fields, values = [], []
    for f, v in [
        ("loan_name", loan_name), ("principal_amount", principal), ("emi_amount", emi_amt),
        ("interest_rate", rate), ("total_installments", total_installments),
        ("paid_installments", paid_installments), ("next_due_date", next_due)
    ]:
        if v is not None:
            fields.append(f"{f} = %s")
            values.append(v)
    values.append(emi_id)
    try:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE emi SET {', '.join(fields)} WHERE emi_id = %s", tuple(values))
            conn.commit()
            print("✅ EMI record updated successfully" if cur.rowcount else "⚠️ No EMI found to update")
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error updating EMI:", e)
        return False
    finally:
        conn.close()


def delete_emi(emi_id):
    conn = create_connection()
    if not conn: return False
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM emi WHERE emi_id = %s", (emi_id,))
            conn.commit()
            print("✅ EMI record deleted successfully" if cur.rowcount else "⚠️ No EMI found to delete")
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error deleting EMI:", e)
        return False
    finally:
        conn.close()

def add_income(transaction_id, user_id, category_id, source, amount, date, note=None):
    conn = create_connection()
    if not conn: return
    try:
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO income 
                (transaction_id, user_id, category_id, source, amount, date, note)
                VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                (transaction_id, user_id, category_id, source, amount, date, note))
            conn.commit()
            print("✅ Income record added")
    except Error as e:
        print("❌ Error adding income:", e)
    finally:
        conn.close()

def get_incomes(income_id=None):
    conn = create_connection()
    if not conn:
        return []
    try:
        with conn.cursor(dictionary=True) as cur:
            if income_id:
                cur.execute("SELECT * FROM income WHERE income_id = %s", (income_id,))
                return cur.fetchone()
            else:
                cur.execute("SELECT * FROM income")
                return cur.fetchall()
    except Error as e:
        print("❌ Error fetching income:", e)
        return []
    finally:
        conn.close()


def update_income(income_id, **fields):
    conn = create_connection()
    if not conn:
        return False
    try:
        updates, values = [], []
        for k, v in fields.items():
            if v is not None:
                updates.append(f"{k} = %s")
                values.append(v)
        if not updates:
            return False
        values.append(income_id)
        with conn.cursor() as cur:
            cur.execute(f"UPDATE income SET {', '.join(updates)} WHERE income_id = %s", tuple(values))
            conn.commit()
            print("✅ Income updated successfully")
            return True
    except Error as e:
        print("❌ Error updating income:", e)
        return False
    finally:
        conn.close()


def delete_income(income_id):
    conn = create_connection()
    if not conn:
        return False
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM income WHERE income_id = %s", (income_id,))
            conn.commit()
            print("🗑️ Income deleted successfully")
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error deleting income:", e)
        return False
    finally:
        conn.close()

def add_investment(transaction_id, user_id, category_id, investment_type, amount_invested, current_value, date_of_investment, note=None):
    conn = create_connection()
    if not conn: return
    try:
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO investment 
                (transaction_id, user_id, category_id, investment_type, amount_invested, current_value, date_of_investment, note)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                (transaction_id, user_id, category_id, investment_type, amount_invested, current_value, date_of_investment, note))
            conn.commit()
            print("✅ Investment record added")
    except Error as e:
        print("❌ Error adding investment:", e)
    finally:
        conn.close()



def add_expense(transaction_id, user_id, category_id, expense_name, amount, payment_method, date, note=None):
    conn = create_connection()
    if not conn: return
    try:
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO expenses 
                (transaction_id, user_id, category_id, expense_name, amount, payment_method, date, note)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                (transaction_id, user_id, category_id, expense_name, amount, payment_method, date, note))
            conn.commit()
            print("✅ Expense added successfully")
    except Error as e:
        print("❌ Error adding expense:", e)
    finally:
        conn.close()

def get_expenses(expense_id=None):
    conn = create_connection()
    if not conn: return []
    try:
        with conn.cursor(dictionary=True) as cur:
            if expense_id:
                cur.execute("SELECT * FROM expenses WHERE expense_id = %s", (expense_id,))
                return cur.fetchone()
            else:
                cur.execute("SELECT * FROM expenses")
                return cur.fetchall()
    except Error as e:
        print("❌ Error fetching expenses:", e)
        return []
    finally:
        conn.close()


def update_expense(expense_id, expense_name=None, amount=None, payment_method=None, date=None, note=None):
    conn = create_connection()
    if not conn or not any([expense_name, amount, payment_method, date, note]): return False
    fields, values = [], []
    for f, v in [
        ("expense_name", expense_name), ("amount", amount),
        ("payment_method", payment_method), ("date", date), ("note", note)
    ]:
        if v is not None:
            fields.append(f"{f} = %s")
            values.append(v)
    values.append(expense_id)
    try:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE expenses SET {', '.join(fields)} WHERE expense_id = %s", tuple(values))
            conn.commit()
            print("✅ Expense updated successfully" if cur.rowcount else "⚠️ No expense found to update")
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error updating expense:", e)
        return False
    finally:
        conn.close()


def delete_expense(expense_id):
    conn = create_connection()
    if not conn: return False
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM expenses WHERE expense_id = %s", (expense_id,))
            conn.commit()
            print("✅ Expense deleted successfully" if cur.rowcount else "⚠️ No expense found to delete")
            return cur.rowcount > 0
    except Error as e:
        print("❌ Error deleting expense:", e)
        return False
    finally:
        conn.close()




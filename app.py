from flask import Flask, request, redirect, render_template, url_for, session, flash
import mysql.connector
from datetime import datetime

app = Flask(__name__)

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="2008",
    database="ledgerly"
)
cursor = conn.cursor(dictionary=True)

@app.route('/')
def home():
    return render_template("login.html")

@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                   (username, email, password))
    db.commit()
    db.close()
    flash("Registration successful!")
    return redirect(url_for('home'))

@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
    user = cursor.fetchone()
    db.close()

    if user:
        session['user'] = user[1]
        flash("Login successful!")
        return redirect('/dashboard')
    else:
        flash("Invalid email or password!")
        return redirect(url_for('home'))

@app.route('/transactions')
def transactions():
    with open("transactions.html") as f:
        return f.read()

@app.route("/gains")
def view_gains():
    cursor.execute("SELECT * FROM transactions WHERE type='gain' ORDER BY date DESC")
    gains = cursor.fetchall()
    return render_template("gains.html", gains=gains)

@app.route('/add-expense', methods=['POST'])
def add_expense():
    if request.method == 'POST':
        title = request.form['title']
        amount = request.form['amount']
        category = request.form['category']
        date = request.form['date']
        note = request.form.get('note', '')

        cursor.execute("""
            INSERT INTO transactions (title, amount, category, date, note, type)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (title, amount, category, date, note, 'expense'))

        conn.commit()
        return redirect('/expenses')

@app.route('/expenses', methods=['GET'])
def expenses():
    cursor.execute("SELECT * FROM transactions WHERE type='expense' ORDER BY date DESC")
    expenses = cursor.fetchall()
    return render_template('expenses.html', expenses=expenses)

@app.route('/edit-expense/<int:id>', methods=['GET', 'POST'])
def edit_expense(id):
    cursor.execute("SELECT * FROM transactions WHERE id = %s", (id,))
    expense = cursor.fetchone()

    if request.method == 'POST':
        title = request.form['title']
        amount = request.form['amount']
        category = request.form['category']
        date = request.form['date']
        note = request.form.get('note', '')

        cursor.execute("""
            UPDATE transactions
            SET title=%s, amount=%s, category=%s, date=%s, note=%s
            WHERE id=%s
        """, (title, amount, category, date, note, id))
        conn.commit()
        return redirect('/expenses')
    return render_template('edit_expense.html', expense=expense)


@app.route("/add-gain", methods=["POST"])
def add_gain():
    title = request.form["title"]
    amount = request.form["amount"]
    category = request.form["category"]
    date = request.form["date"]
    note = request.form.get("note", "")
    cursor.execute("""
        INSERT INTO transactions (title, amount, category, date, note, type)
        VALUES (%s, %s, %s, %s, %s, 'gain')
    """, (title, amount, category, date, note))
    conn.commit()
    return redirect("/gains")

from flask import Flask, request, redirect, render_template, url_for, session, flash
import mysql.connector
from datetime import datetime

app = Flask(__name__)

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="2008",
    database="ledgerly"
)
cursor = conn.cursor(dictionary=True)

@app.route('/')
def home():
    return render_template("login.html")

@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                   (username, email, password))
    db.commit()
    db.close()
    flash("Registration successful!")
    return redirect(url_for('home'))

@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
    user = cursor.fetchone()
    db.close()

    if user:
        session['user'] = user[1]
        flash("Login successful!")
        return redirect('/dashboard')
    else:
        flash("Invalid email or password!")
        return redirect(url_for('home'))

@app.route('/transactions')
def transactions():
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="2008",
        database="ledgerly"
    )
    cur = db.cursor(dictionary=True)

    # Get all expenses
    cur.execute("SELECT * FROM transactions WHERE type='expense'")
    expenses = cur.fetchall()

    # Get all gains
    cur.execute("SELECT * FROM transactions WHERE type='gain'")
    gains = cur.fetchall()

    now = datetime.now()
    current_year = now.year
    current_month = now.month

    # Daily graph data for the current month
    cur.execute("""
        SELECT 
            DAY(date) AS day,
            SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) AS total_expense,
            SUM(CASE WHEN type = 'gain' THEN amount ELSE 0 END) AS total_gain
        FROM transactions
        WHERE MONTH(date) = %s AND YEAR(date) = %s
        GROUP BY day
        ORDER BY day
    """, (current_month, current_year))
    graph_data = cur.fetchall()
    db.close()

    # Prepare data arrays
    labels = [f"{row['day']:02d}" for row in graph_data]  # '01', '02', ...
    expense_data = [row['total_expense'] for row in graph_data]
    gain_data = [row['total_gain'] for row in graph_data]

    return render_template(
        'transactions.html',
        expenses=expenses,
        gains=gains,
        labels=labels,
        expense_data=expense_data,
        gain_data=gain_data,
        now=now
    )


@app.route("/gains")
def view_gains():
    cursor.execute("SELECT * FROM transactions WHERE type='gain' ORDER BY date DESC")
    gains = cursor.fetchall()
    return render_template("gains.html", gains=gains)

@app.route('/add-expense', methods=['POST'])
def add_expense():
    if request.method == 'POST':
        title = request.form['title']
        amount = request.form['amount']
        category = request.form['category']
        date = request.form['date']
        note = request.form.get('note', '')

        cursor.execute("""
            INSERT INTO transactions (title, amount, category, date, note, type)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (title, amount, category, date, note, 'expense'))

        conn.commit()
        return redirect('/expenses')

@app.route('/expenses', methods=['GET'])
def expenses():
    cursor.execute("SELECT * FROM transactions WHERE type='expense' ORDER BY date DESC")
    expenses = cursor.fetchall()
    return render_template('expenses.html', expenses=expenses)

@app.route('/edit-expense/<int:id>', methods=['GET', 'POST'])
def edit_expense(id):
    # Example logic to fetch and update expense from DB
    conn = mysql.connection
    cursor = conn.cursor()

    if request.method == 'POST':
        title = request.form['title']
        amount = request.form['amount']
        date = request.form['date']
        category = request.form['category']

        cursor.execute("""
            UPDATE transactions
            SET title = %s, amount = %s, date = %s, category = %s 
            WHERE type = 'expense'
        """, (title, amount, date, category, id))
        conn.commit()
        cursor.close()
        return redirect(url_for('transactions'))

    cursor.execute("SELECT * FROM expenses WHERE id = %s", (id,))
    expense = cursor.fetchone()
    cursor.close()
    return render_template("edit_expense.html", expense=expense)



@app.route("/add-gain", methods=["POST"])
def add_gain():
    title = request.form["title"]
    amount = request.form["amount"]
    category = request.form["category"]
    date = request.form["date"]
    note = request.form.get("note", "")
    cursor.execute("""
        INSERT INTO transactions (title, amount, category, date, note, type)
        VALUES (%s, %s, %s, %s, %s, 'gain')
    """, (title, amount, category, date, note))
    conn.commit()
    return redirect("/gains")

@app.route('/edit-gain/<int:id>', methods=['GET', 'POST'])
def edit_gain(id):
    cursor.execute("SELECT * FROM transactions WHERE id = %s AND type = 'gain'", (id,))
    gain = cursor.fetchone()

    if request.method == 'POST':
        title = request.form['title']
        amount = request.form['amount']
        category = request.form['category']
        date = request.form['date']
        note = request.form.get('note', '')

        cursor.execute("""
            UPDATE transactions
            SET title=%s, amount=%s, category=%s, date=%s, note=%s
            WHERE id=%s AND type='gain'
        """, (title, amount, category, date, note, id))
        conn.commit()
        return redirect('/gains')

    return render_template('edit_gain.html', gain=gain)

@app.route('/profit-loss')
def profit_loss():
    cursor.execute("SELECT SUM(amount) AS total_gains FROM transactions WHERE type='gain'")
    total_gains = cursor.fetchone()['total_gains'] or 0

    cursor.execute("SELECT SUM(amount) AS total_expenses FROM transactions WHERE type='expense'")
    total_expenses = cursor.fetchone()['total_expenses'] or 0

    profit = total_gains - total_expenses

    # Monthly data for line chart
    cursor.execute("""
        SELECT DATE_FORMAT(date, '%Y-%m') as month,
               SUM(CASE WHEN type='gain' THEN amount ELSE 0 END) as total_gains,
               SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) as total_expenses
        FROM transactions
        GROUP BY month
        ORDER BY month
    """)
    monthly_data = cursor.fetchall()

    months = [row['month'] for row in monthly_data]
    monthly_gains = [row['total_gains'] for row in monthly_data]
    monthly_expenses = [row['total_expenses'] for row in monthly_data]

    return render_template('profit_loss.html',
                           total_gains=total_gains,
                           total_expenses=total_expenses,
                           profit=profit,
                           months=months,
                           monthly_gains=monthly_gains,
                           monthly_expenses=monthly_expenses)


@app.route('/dashboard')
def dashboard():
    # Dummy values for testing
    total_receivables = 384500
    receivable_current = 342250
    receivable_overdue = 42250

    total_payables = 2254500
    payable_current = 242250
    payable_overdue = 12250

    total_gains = 4500000
    total_expenses = 3250000
    net_profit = total_gains - total_expenses

    cash_in_bank = 1850000
    last_updated = "18 July 2025"

    months = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]
    cashflow = [100000, 800000, 800000, 800000, 950000, 1200000, 1400000, 1600000, 1700000, 1850000, 1900000, 1950000]
    gains_data = [150000, 350000, 400000, 500000, 600000, 700000, 750000, 800000, 820000, 850000, 870000, 900000]
    expenses_data = [50000, 200000, 250000, 300000, 400000, 420000, 460000, 500000, 520000, 550000, 570000, 600000]

    return render_template("dashboard.html",
                           total_receivables=total_receivables,
                           receivable_current=receivable_current,
                           receivable_overdue=receivable_overdue,
                           total_payables=total_payables,
                           payable_current=payable_current,
                           payable_overdue=payable_overdue,
                           total_gains=total_gains,
                           total_expenses=total_expenses,
                           net_profit=net_profit,
                           cash_in_bank=cash_in_bank,
                           last_updated=last_updated,
                           months=months,
                           cashflow=cashflow,
                           gains_data=gains_data,
                           expenses_data=expenses_data)




if __name__ == '__main__':
    app.run(debug=True)

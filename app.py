import pandas as pd
import psycopg2
from flask import Flask, render_template, request, redirect, session, send_file
from database.db_connection import get_connection

app = Flask(__name__)
app.secret_key = "ems_secret_key_123"



# ---------------- LOGIN ----------------
# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid login")

    return render_template("login.html")



# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    search = request.args.get("search")

    conn = get_connection()
    cur = conn.cursor()

    # Employee list
    if search:
        cur.execute("""
            SELECT id, name, department, role, basic_salary, net_salary
            FROM employees
            WHERE name ILIKE %s OR CAST(id AS TEXT) ILIKE %s
        """, (f"%{search}%", f"%{search}%"))
    else:
        cur.execute("""
            SELECT id, name, department, role, basic_salary, net_salary
            FROM employees
            ORDER BY id
        """)

    employees = cur.fetchall()

    # --- Stats calculations ---

    # total employees
    cur.execute("SELECT COUNT(*) FROM employees")
    total = cur.fetchone()[0]

    # departments count
    cur.execute("SELECT COUNT(DISTINCT department) FROM employees")
    departments = cur.fetchone()[0]

    # average salary
    cur.execute("SELECT AVG(basic_salary) FROM employees")
    avg_salary = cur.fetchone()[0]

    if avg_salary:
        avg_salary = int(avg_salary)
    else:
        avg_salary = 0

    cur.close()
    conn.close()

    return render_template(
        "dashboard.html",
        employees=employees,
        total=total,
        departments=departments,
        avg_salary=avg_salary
    )



# ---------------- ADD EMPLOYEE ----------------
@app.route("/add_employee", methods=["POST"])
def add_employee():
    name = request.form["name"]
    dept = request.form["department"]
    role = request.form["role"]
    salary = int(request.form["salary"])

    emp_pf = salary * 0.12
    empr_pf = salary * 0.12
    net_salary = salary - emp_pf
    total_pf = emp_pf + empr_pf

    conn = get_connection()
    cur = conn.cursor()

    # 1. Insert employee
    cur.execute("""
        INSERT INTO employees
        (name, department, role, basic_salary, employee_pf, employer_pf, net_salary)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
        RETURNING id
    """, (name, dept, role, salary, emp_pf, empr_pf, net_salary))

    emp_id = cur.fetchone()[0]

    # 2. Insert into salary table
    cur.execute("""
        INSERT INTO salary (employee_id, employee_pf, employer_pf, net_salary)
        VALUES (%s, %s, %s, %s)
    """, (emp_id, emp_pf, empr_pf, net_salary))

    # 3. Insert into PF records
    cur.execute("""
        INSERT INTO pf_records (employee_id, employee_pf, employer_pf, total_pf)
        VALUES (%s, %s, %s, %s)
    """, (emp_id, emp_pf, empr_pf, total_pf))

    conn.commit()
    cur.close()
    conn.close()

    return redirect("/dashboard")

# ---------------- DELETE EMPLOYEE ----------------
@app.route("/delete/<int:emp_id>")
def delete_employee(emp_id):
    conn = get_connection()
    cur = conn.cursor()

    # 1. delete salary record first
    cur.execute("DELETE FROM salary WHERE employee_id=%s", (emp_id,))

    # 2. delete PF record (if exists)
    cur.execute("DELETE FROM pf_records WHERE employee_id=%s", (emp_id,))

    # 3. delete employee
    cur.execute("DELETE FROM employees WHERE id=%s", (emp_id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect("/dashboard")


# ---------------- EDIT EMPLOYEE PAGE ----------------
@app.route("/edit/<int:emp_id>")
def edit_employee(emp_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM employees WHERE id=%s", (emp_id,))
    employee = cur.fetchone()
    conn.close()

    return render_template("edit_employee.html", emp=employee)


# ---------------- UPDATE EMPLOYEE ----------------
@app.route("/update/<int:emp_id>", methods=["POST"])
def update_employee(emp_id):
    name = request.form["name"]
    dept = request.form["department"]
    role = request.form["role"]
    salary = int(request.form["salary"])

    emp_pf = salary * 0.12
    empr_pf = salary * 0.12
    net_salary = salary - emp_pf

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE employees
        SET name=%s, department=%s, role=%s,
            basic_salary=%s,
            employee_pf=%s,
            employer_pf=%s,
            net_salary=%s
        WHERE id=%s
    """, (name, dept, role, salary, emp_pf, empr_pf, net_salary, emp_id))

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ---------------- EXPORT TO EXCEL ----------------
@app.route("/export")
def export_excel():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, name, department, role,
               basic_salary, employee_pf,
               employer_pf, net_salary
        FROM employees
        ORDER BY id
    """)

    rows = cur.fetchall()
    conn.close()

    columns = [
        "ID", "Name", "Department", "Role",
        "Basic Salary", "Employee PF",
        "Employer PF", "Net Salary"
    ]

    df = pd.DataFrame(rows, columns=columns)

    file_path = "employees.xlsx"
    df.to_excel(file_path, index=False)

    return send_file(file_path, as_attachment=True)


@app.route("/pf")
def view_pf():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT e.id, e.name, e.basic_salary,
               p.employee_pf, p.employer_pf, p.total_pf
        FROM employees e
        JOIN pf_records p ON e.id = p.employee_id
        ORDER BY e.id
    """)

    records = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("pf.html", records=records)


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

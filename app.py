import os
from dotenv import load_dotenv
load_dotenv()

import pymssql
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")


def get_connection():
    return pymssql.connect(
        server=os.environ["SQL_SERVER"],       # dhruvi-sql-server.database.windows.net
        user=os.environ["SQL_USER"],           # dhruvijain
        password=os.environ["SQL_PASSWORD"],   # Atlas@1234
        database=os.environ["SQL_DATABASE"],   # EmployeeDB
        as_dict=True
    )


@app.route("/")
def index():
    search = request.args.get("search", "")
    conn = get_connection()
    cursor = conn.cursor()
    if search:
        cursor.execute(
            "SELECT * FROM Employee WHERE EmployeeName LIKE %s OR Department LIKE %s",
            (f"%{search}%", f"%{search}%")
        )
    else:
        cursor.execute("SELECT * FROM Employee")
    employees = cursor.fetchall()
    conn.close()
    return render_template("index.html", employees=employees, search=search)


@app.route("/add", methods=["POST"])
def add():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    department = request.form.get("department", "").strip()
    designation = request.form.get("designation", "").strip()
    salary = request.form.get("salary", "").strip()

    if not name or not email or not salary:
        flash("Name, Email and Salary are required.", "error")
        return redirect(url_for("index"))

    try:
        salary_val = float(salary)
    except ValueError:
        flash("Salary must be a number.", "error")
        return redirect(url_for("index"))

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO Employee (EmployeeName, Email, Department, Designation, Salary) "
            "VALUES (%s, %s, %s, %s, %s)",
            (name, email, department, designation, salary_val)
        )
        conn.commit()
        flash("Employee added successfully.", "success")
    except pymssql.IntegrityError:
        flash("An employee with that email already exists.", "error")
    finally:
        conn.close()
    return redirect(url_for("index"))


@app.route("/edit/<int:emp_id>", methods=["GET", "POST"])
def edit(emp_id):
    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        designation = request.form.get("designation", "").strip()
        salary = request.form.get("salary", "").strip()

        try:
            salary_val = float(salary)
        except ValueError:
            flash("Salary must be a number.", "error")
            conn.close()
            return redirect(url_for("edit", emp_id=emp_id))

        cursor.execute(
            "UPDATE Employee SET EmployeeName=%s, Email=%s, Department=%s, "
            "Designation=%s, Salary=%s WHERE EmployeeID=%s",
            (name, email, department, designation, salary_val, emp_id)
        )
        conn.commit()
        conn.close()
        flash("Employee updated successfully.", "success")
        return redirect(url_for("index"))

    cursor.execute("SELECT * FROM Employee WHERE EmployeeID=%s", (emp_id,))
    employee = cursor.fetchone()
    conn.close()
    if not employee:
        flash("Employee not found.", "error")
        return redirect(url_for("index"))
    return render_template("edit.html", employee=employee)


@app.route("/delete/<int:emp_id>", methods=["POST"])
def delete(emp_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Employee WHERE EmployeeID=%s", (emp_id,))
    conn.commit()
    conn.close()
    flash("Employee deleted.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)
app.secret_key = "supersecretkey"

USERNAME = "admin"
PASSWORD = "1234"

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == USERNAME and request.form["password"] == PASSWORD:
            session["user"] = "admin"
            return redirect("/")
    return render_template("login.html")


@app.route("/", methods=["GET", "POST"])
def home():
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("sales.db")

    query = "SELECT * FROM sales"
    selected_date = None

    if request.method == "POST":
        selected_date = request.form.get("date")
        if selected_date:
            query = f"SELECT * FROM sales WHERE date = '{selected_date}'"

    df = pd.read_sql_query(query, conn)

    total_sales = df["amount"].sum() if not df.empty else 0
    district_sales = df.groupby("district")["amount"].sum() if not df.empty else pd.Series()

    conn.close()

    return render_template(
        "index.html",
        total_sales=total_sales,
        districts=district_sales.index.tolist(),
        amounts=district_sales.values.tolist(),
        selected_date=selected_date
    )


@app.route("/upload", methods=["POST"])
def upload():
    if "user" not in session:
        return redirect("/login")

    file = request.files["file"]
    df = pd.read_excel(file)

    conn = sqlite3.connect("sales.db")
    df.to_sql("sales", conn, if_exists="append", index=False)
    conn.close()

    return redirect("/")


@app.route("/download")
def download():
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("sales.db")
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()

    pdf_path = "report.pdf"
    doc = SimpleDocTemplate(pdf_path)
    elements = []

    styles = getSampleStyleSheet()
    elements.append(Paragraph("Sales Report", styles["Title"]))
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph(f"Total Sales: ₹{df['amount'].sum()}", styles["Normal"]))

    doc.build(elements)

    return send_file(pdf_path, as_attachment=True)


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)
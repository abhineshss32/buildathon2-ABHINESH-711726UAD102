import csv
import io
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, Response
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///expenses.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

MONTHLY_BUDGET = 15000.0


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow)


@app.route("/")
def index():
    expenses = Expense.query.order_by(Expense.date.desc(), Expense.id.desc()).all()
    total_spent = sum(e.amount for e in expenses)
    budget_percent = min((total_spent / MONTHLY_BUDGET) * 100, 100) if MONTHLY_BUDGET else 0

    return render_template(
        "index.html",
        expenses=expenses,
        total_spent=total_spent,
        monthly_budget=MONTHLY_BUDGET,
        budget_percent=budget_percent,
    )


@app.route("/add", methods=["GET", "POST"])
def add_expense():
    if request.method == "POST":
        title = request.form["title"].strip()
        amount = float(request.form["amount"])
        category = request.form["category"]
        date_str = request.form.get("date")
        date_obj = (
            datetime.strptime(date_str, "%Y-%m-%d").date()
            if date_str
            else datetime.utcnow().date()
        )

        new_expense = Expense(
            title=title, amount=amount, category=category, date=date_obj
        )
        db.session.add(new_expense)
        db.session.commit()
        return redirect(url_for("index"))

    return render_template("add.html")


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    db.session.delete(expense)
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/export")
def export_csv():
    expenses = Expense.query.order_by(Expense.date.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Title", "Category", "Amount (INR)"])

    for e in expenses:
        writer.writerow([e.date.strftime("%Y-%m-%d"), e.title, e.category, e.amount])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=expenses.csv"},
    )


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
import os
import sqlite3
from datetime import datetime

from flask import Flask, jsonify, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "finpilot-simple-local-secret")
DB_PATH = os.path.join(os.path.dirname(__file__), "finpilot.db")


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS financial_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            monthly_income REAL NOT NULL,
            monthly_expenses REAL NOT NULL,
            savings REAL NOT NULL,
            investments REAL NOT NULL,
            debt REAL NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            savings_rate REAL NOT NULL,
            expense_ratio REAL NOT NULL,
            emergency_fund_months REAL NOT NULL,
            debt_ratio REAL NOT NULL,
            investment_ratio REAL NOT NULL,
            financial_health_score REAL NOT NULL,
            recommendation_text TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            goal_name TEXT NOT NULL,
            target_amount REAL NOT NULL,
            current_savings_for_goal REAL NOT NULL,
            timeline_months INTEGER NOT NULL,
            monthly_saving_capacity REAL NOT NULL,
            remaining_amount REAL NOT NULL,
            required_monthly_saving REAL NOT NULL,
            saving_gap REAL NOT NULL,
            status TEXT NOT NULL,
            recommendation TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS budget_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            monthly_income REAL NOT NULL,
            needs_expense REAL NOT NULL,
            wants_expense REAL NOT NULL,
            savings_investments REAL NOT NULL,
            ideal_needs REAL NOT NULL,
            ideal_wants REAL NOT NULL,
            ideal_savings REAL NOT NULL,
            needs_difference REAL NOT NULL,
            wants_difference REAL NOT NULL,
            savings_difference REAL NOT NULL,
            needs_status TEXT NOT NULL,
            wants_status TEXT NOT NULL,
            savings_status TEXT NOT NULL,
            recommendation TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )
    conn.commit()
    conn.close()


def clamp(value, minimum=0, maximum=1):
    return max(minimum, min(value, maximum))


def calculate_score(profile):
    income = profile["monthly_income"]
    expenses = profile["monthly_expenses"]
    savings = profile["savings"]
    investments = profile["investments"]
    debt = profile["debt"]

    savings_rate = (income - expenses) / income if income > 0 else 0
    expense_ratio = expenses / income if income > 0 else 0
    emergency_fund_months = savings / expenses if expenses > 0 else 0
    debt_ratio = debt / income if income > 0 else 0
    investment_ratio = investments / income if income > 0 else 0

    score = (
        clamp(savings_rate / 0.30) * 40
        + clamp(emergency_fund_months / 6) * 30
        + (1 - clamp(debt_ratio / 3)) * 20
        + clamp(investment_ratio / 0.15) * 10
    )

    strengths = []
    weaknesses = []
    recommendations = []

    if savings_rate >= 0.20:
        strengths.append("Your savings rate is healthy.")
    else:
        weaknesses.append("Savings rate is below 20%.")
        recommendations.append("Reduce expenses and increase monthly savings.")

    if emergency_fund_months >= 3:
        strengths.append("Your emergency fund covers at least 3 months.")
    else:
        weaknesses.append("Emergency fund is below 3 months.")
        recommendations.append("Build an emergency fund.")

    if debt_ratio <= 3:
        strengths.append("Your debt ratio is within the recommended range.")
    else:
        weaknesses.append("Debt ratio is above 3.")
        recommendations.append("Reduce debt before taking more financial risk.")

    if investment_ratio >= 0.10:
        strengths.append("You have a good investment habit.")
    else:
        weaknesses.append("Investment ratio is below 10%.")
        recommendations.append("Start small monthly investments.")

    if score > 80:
        recommendations.append("You have strong financial health.")

    if not strengths:
        strengths.append("You have a clear starting point to improve.")

    return {
        "savings_rate": round(savings_rate, 4),
        "expense_ratio": round(expense_ratio, 4),
        "emergency_fund_months": round(emergency_fund_months, 2),
        "debt_ratio": round(debt_ratio, 2),
        "investment_ratio": round(investment_ratio, 4),
        "financial_health_score": round(score, 2),
        "recommendation_text": " ".join(recommendations),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "recommendations": recommendations,
    }


def parse_non_negative_numbers(data, fields):
    try:
        values = {field: float(data[field]) for field in fields}
    except (KeyError, TypeError, ValueError):
        raise ValueError("All fields must be valid numbers.")

    if any(value < 0 for value in values.values()):
        raise ValueError("Values cannot be negative.")

    return values


def calculate_goal(goal):
    remaining_amount = max(goal["target_amount"] - goal["current_savings_for_goal"], 0)
    required_monthly_saving = remaining_amount / goal["timeline_months"]
    saving_gap = required_monthly_saving - goal["monthly_saving_capacity"]

    if goal["monthly_saving_capacity"] >= required_monthly_saving:
        status = "Achievable"
        recommendation = "You are on track to achieve this goal."
    else:
        status = "Not Achievable Yet"
        recommendation = f"You need to save Rs. {saving_gap:.2f} more per month or increase your timeline."

    return {
        "remaining_amount": round(remaining_amount, 2),
        "required_monthly_saving": round(required_monthly_saving, 2),
        "saving_gap": round(saving_gap, 2),
        "status": status,
        "recommendation": recommendation,
    }


def calculate_budget(budget):
    ideal_needs = budget["monthly_income"] * 0.50
    ideal_wants = budget["monthly_income"] * 0.30
    ideal_savings = budget["monthly_income"] * 0.20

    needs_difference = budget["needs_expense"] - ideal_needs
    wants_difference = budget["wants_expense"] - ideal_wants
    savings_difference = budget["savings_investments"] - ideal_savings

    needs_status = "Good" if budget["needs_expense"] <= ideal_needs else "Overspending"
    wants_status = "Good" if budget["wants_expense"] <= ideal_wants else "Overspending"
    savings_status = "Good" if budget["savings_investments"] >= ideal_savings else "Needs Improvement"

    recommendations = []
    if needs_status == "Overspending":
        recommendations.append("Reduce fixed expenses such as rent, utilities, subscriptions, or loan commitments.")
    if wants_status == "Overspending":
        recommendations.append("Reduce discretionary spending such as shopping, dining out, and entertainment.")
    if savings_status == "Needs Improvement":
        recommendations.append("Increase monthly savings or investments toward the 20% target.")
    if not recommendations:
        recommendations.append("Your monthly budget is well balanced.")

    return {
        "ideal_needs": round(ideal_needs, 2),
        "ideal_wants": round(ideal_wants, 2),
        "ideal_savings": round(ideal_savings, 2),
        "needs_difference": round(needs_difference, 2),
        "wants_difference": round(wants_difference, 2),
        "savings_difference": round(savings_difference, 2),
        "needs_status": needs_status,
        "wants_status": wants_status,
        "savings_status": savings_status,
        "recommendation": " ".join(recommendations),
        "recommendations": recommendations,
    }


def current_user_id():
    return session.get("user_id")


@app.route("/")
def home():
    return render_template("index.html")


@app.post("/api/register")
def register():
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or "@" not in email or len(password) < 6:
        return jsonify({"error": "Enter a name, valid email, and 6+ character password."}), 400

    conn = connect_db()
    try:
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, generate_password_hash(password)),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "This email is already registered."}), 409

    session["user_id"] = cursor.lastrowid
    session["user_name"] = name
    conn.close()
    return jsonify({"user": {"id": session["user_id"], "name": name, "email": email}})


@app.post("/api/login")
def login():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    conn = connect_db()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    return jsonify({"user": {"id": user["id"], "name": user["name"], "email": user["email"]}})


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out."})


@app.get("/api/me")
def me():
    if not current_user_id():
        return jsonify({"user": None})
    return jsonify({"user": {"id": session["user_id"], "name": session["user_name"]}})


@app.post("/api/profile")
def submit_profile():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"error": "Please login first."}), 401

    data = request.get_json() or {}
    try:
        profile = parse_non_negative_numbers(
            data,
            ["monthly_income", "monthly_expenses", "savings", "investments", "debt"],
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if profile["monthly_income"] <= 0 or profile["monthly_expenses"] <= 0:
        return jsonify({"error": "Income and expenses must be greater than 0."}), 400

    assessment = calculate_score(profile)
    created_at = datetime.utcnow().isoformat(timespec="seconds") + "Z"

    conn = connect_db()
    conn.execute(
        """
        INSERT INTO financial_profiles
        (user_id, monthly_income, monthly_expenses, savings, investments, debt, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            profile["monthly_income"],
            profile["monthly_expenses"],
            profile["savings"],
            profile["investments"],
            profile["debt"],
            created_at,
        ),
    )
    conn.execute(
        """
        INSERT INTO assessments
        (user_id, savings_rate, expense_ratio, emergency_fund_months, debt_ratio,
         investment_ratio, financial_health_score, recommendation_text, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            assessment["savings_rate"],
            assessment["expense_ratio"],
            assessment["emergency_fund_months"],
            assessment["debt_ratio"],
            assessment["investment_ratio"],
            assessment["financial_health_score"],
            assessment["recommendation_text"],
            created_at,
        ),
    )
    conn.commit()
    conn.close()

    return jsonify({"assessment": assessment})


@app.post("/api/goals")
def create_goal():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"error": "Please login first."}), 401

    data = request.get_json() or {}
    goal_name = data.get("goal_name", "").strip()
    if not goal_name:
        return jsonify({"error": "Goal name is required."}), 400

    try:
        goal = parse_non_negative_numbers(
            data,
            ["target_amount", "current_savings_for_goal", "timeline_months", "monthly_saving_capacity"],
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if goal["target_amount"] <= 0 or goal["timeline_months"] <= 0:
        return jsonify({"error": "Target amount and timeline must be greater than 0."}), 400

    goal["timeline_months"] = int(goal["timeline_months"])
    result = calculate_goal(goal)
    created_at = datetime.utcnow().isoformat(timespec="seconds") + "Z"

    conn = connect_db()
    cursor = conn.execute(
        """
        INSERT INTO goals
        (user_id, goal_name, target_amount, current_savings_for_goal, timeline_months,
         monthly_saving_capacity, remaining_amount, required_monthly_saving, saving_gap,
         status, recommendation, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            goal_name,
            goal["target_amount"],
            goal["current_savings_for_goal"],
            goal["timeline_months"],
            goal["monthly_saving_capacity"],
            result["remaining_amount"],
            result["required_monthly_saving"],
            result["saving_gap"],
            result["status"],
            result["recommendation"],
            created_at,
        ),
    )
    conn.commit()
    conn.close()

    return jsonify({"goal": {"id": cursor.lastrowid, "goal_name": goal_name, **goal, **result, "created_at": created_at}})


@app.get("/api/goals/latest")
def latest_goal():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"error": "Please login first."}), 401

    conn = connect_db()
    row = conn.execute("SELECT * FROM goals WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,)).fetchone()
    conn.close()
    return jsonify({"goal": dict(row) if row else None})


@app.get("/api/goals")
def list_goals():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"error": "Please login first."}), 401

    conn = connect_db()
    rows = conn.execute("SELECT * FROM goals WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()
    conn.close()
    return jsonify({"goals": [dict(row) for row in rows]})


@app.post("/api/budget")
def create_budget():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"error": "Please login first."}), 401

    data = request.get_json() or {}
    try:
        budget = parse_non_negative_numbers(
            data,
            ["monthly_income", "needs_expense", "wants_expense", "savings_investments"],
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if budget["monthly_income"] <= 0:
        return jsonify({"error": "Monthly income must be greater than 0."}), 400

    result = calculate_budget(budget)
    created_at = datetime.utcnow().isoformat(timespec="seconds") + "Z"

    conn = connect_db()
    cursor = conn.execute(
        """
        INSERT INTO budget_analysis
        (user_id, monthly_income, needs_expense, wants_expense, savings_investments,
         ideal_needs, ideal_wants, ideal_savings, needs_difference, wants_difference,
         savings_difference, needs_status, wants_status, savings_status, recommendation, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            budget["monthly_income"],
            budget["needs_expense"],
            budget["wants_expense"],
            budget["savings_investments"],
            result["ideal_needs"],
            result["ideal_wants"],
            result["ideal_savings"],
            result["needs_difference"],
            result["wants_difference"],
            result["savings_difference"],
            result["needs_status"],
            result["wants_status"],
            result["savings_status"],
            result["recommendation"],
            created_at,
        ),
    )
    conn.commit()
    conn.close()

    return jsonify({"budget": {"id": cursor.lastrowid, **budget, **result, "created_at": created_at}})


@app.get("/api/budget/latest")
def latest_budget():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"error": "Please login first."}), 401

    conn = connect_db()
    row = conn.execute(
        "SELECT * FROM budget_analysis WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (user_id,),
    ).fetchone()
    conn.close()
    return jsonify({"budget": dict(row) if row else None})


@app.get("/api/budget")
def list_budget():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"error": "Please login first."}), 401

    conn = connect_db()
    rows = conn.execute("SELECT * FROM budget_analysis WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()
    conn.close()
    return jsonify({"budget": [dict(row) for row in rows]})


@app.get("/api/latest")
def latest():
    user_id = current_user_id()
    if not user_id:
        return jsonify({"error": "Please login first."}), 401

    conn = connect_db()
    row = conn.execute(
        "SELECT * FROM assessments WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (user_id,),
    ).fetchone()
    conn.close()

    if not row:
        return jsonify({"assessment": None})

    return jsonify({"assessment": dict(row)})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)

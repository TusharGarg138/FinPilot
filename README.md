# FinPilot Simple: Personal Finance Health Analyzer

FinPilot Simple is a local personal finance web app built with Flask, SQLite, HTML, CSS, and vanilla JavaScript.

It does not use React, npm, Node.js, paid APIs, paid databases, paid AI models, real banking integrations, real financial data APIs, or payment gateways.

## Features

- Register and login
- Financial Health Score calculator
- Recommendation dashboard
- Goal Planner
- Monthly Budget Analyzer using the 50/30/20 rule
- SQLite database stored locally
- Clean responsive UI

## Setup

Open PowerShell or Command Prompt:

```powershell
cd E:\FinPilot-Simple
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

If `python` is not recognized, install Python from:

```text
https://www.python.org/downloads/
```

## Database Tables

### users

- id
- name
- email
- password_hash

### financial_profiles

- id
- user_id
- monthly_income
- monthly_expenses
- savings
- investments
- debt
- created_at

### assessments

- id
- user_id
- savings_rate
- expense_ratio
- emergency_fund_months
- debt_ratio
- investment_ratio
- financial_health_score
- recommendation_text
- created_at

### goals

- id
- user_id
- goal_name
- target_amount
- current_savings_for_goal
- timeline_months
- monthly_saving_capacity
- remaining_amount
- required_monthly_saving
- saving_gap
- status
- recommendation
- created_at

### budget_analysis

- id
- user_id
- monthly_income
- needs_expense
- wants_expense
- savings_investments
- ideal_needs
- ideal_wants
- ideal_savings
- needs_difference
- wants_difference
- savings_difference
- needs_status
- wants_status
- savings_status
- recommendation
- created_at

## API Endpoints

### Auth

- `POST /api/register`
- `POST /api/login`
- `POST /api/logout`
- `GET /api/me`

### Financial Health

- `POST /api/profile`
- `GET /api/latest`

### Goal Planner

- `POST /api/goals`
- `GET /api/goals/latest`
- `GET /api/goals`

### Budget Analyzer

- `POST /api/budget`
- `GET /api/budget/latest`
- `GET /api/budget`

## Sample Goal Input

```json
{
  "goal_name": "Laptop",
  "target_amount": 80000,
  "current_savings_for_goal": 20000,
  "timeline_months": 10,
  "monthly_saving_capacity": 5000
}
```

## Sample Goal Output

```json
{
  "remaining_amount": 60000,
  "required_monthly_saving": 6000,
  "saving_gap": 1000,
  "status": "Not Achievable Yet",
  "recommendation": "You need to save Rs. 1000.00 more per month or increase your timeline."
}
```

## Sample Budget Input

```json
{
  "monthly_income": 50000,
  "needs_expense": 26000,
  "wants_expense": 17000,
  "savings_investments": 7000
}
```

## Sample Budget Output

```json
{
  "ideal_needs": 25000,
  "ideal_wants": 15000,
  "ideal_savings": 10000,
  "needs_status": "Overspending",
  "wants_status": "Overspending",
  "savings_status": "Needs Improvement",
  "recommendation": "Reduce fixed expenses such as rent, utilities, subscriptions, or loan commitments. Reduce discretionary spending such as shopping, dining out, and entertainment. Increase monthly savings or investments toward the 20% target."
}
```

## Interview Explanation

FinPilot is intentionally simple and modular. Flask handles REST endpoints, SQLite stores local data, plain helper functions perform financial calculations, and the frontend calls APIs with `fetch`. The app is easy to explain because each feature follows the same flow:

1. Validate user input.
2. Calculate rule-based metrics locally.
3. Save the result in SQLite.
4. Return JSON to update the dashboard.

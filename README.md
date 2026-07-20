# 💰 FinPilot – Personal Finance Health Analyzer

A full-stack personal finance web application that helps users evaluate their financial health, analyze monthly budgets, plan savings goals, and receive personalized financial recommendations.

Built with **Flask**, **SQLite**, **HTML**, **CSS**, and **Vanilla JavaScript**, FinPilot focuses on making personal finance simple through data-driven insights and an intuitive user interface.

---

## ✨ Features

- 🔐 Secure User Registration & Login
- 📊 Financial Health Score Calculator
- 💡 Personalized Financial Recommendations
- 🎯 Savings Goal Planner
- 💵 Budget Analyzer based on the **50/30/20 Rule**
- 🗄️ Local SQLite Database
- 📱 Responsive & Clean User Interface

---

## 🛠 Tech Stack

| Category | Technologies |
|----------|--------------|
| Backend | Flask (Python) |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| API | REST API |
| Authentication | Password Hashing |

---

## 📂 Project Structure

```
FinPilot/
│
├── app.py
├── requirements.txt
├── database.db
├── templates/
├── static/
├── routes/
├── models/
├── utils/
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone <repository-url>
cd FinPilot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Environment

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
python app.py
```

Open your browser and visit:

```
http://127.0.0.1:5000
```

---

# 📊 Modules

## 1️⃣ Financial Health Analyzer

Calculates a comprehensive financial health score using:

- Monthly Income
- Expenses
- Savings
- Investments
- Debt

Outputs:

- Financial Health Score
- Savings Rate
- Debt Ratio
- Investment Ratio
- Emergency Fund Analysis
- Personalized Recommendations

---

## 2️⃣ Budget Analyzer

Evaluates monthly spending using the popular **50/30/20 Budgeting Rule**.

Provides:

- Needs Analysis
- Wants Analysis
- Savings Analysis
- Spending Comparison
- Actionable Recommendations

---

## 3️⃣ Goal Planner

Helps users determine whether a financial goal is achievable.

Calculates:

- Remaining Amount
- Required Monthly Savings
- Saving Gap
- Goal Status
- Suggestions to Reach the Goal

---

# 🗄 Database Schema

### Users

- id
- name
- email
- password_hash

### Financial Profiles

- income
- expenses
- savings
- investments
- debt

### Assessments

Stores calculated:

- Financial Score
- Savings Rate
- Debt Ratio
- Emergency Fund
- Recommendations

### Goals

Stores:

- Target Amount
- Current Savings
- Timeline
- Saving Gap
- Goal Status

### Budget Analysis

Stores:

- Needs
- Wants
- Savings
- Budget Status
- Recommendations

---

# 🔌 REST API Endpoints

## Authentication

```
POST /api/register
POST /api/login
POST /api/logout
GET  /api/me
```

## Financial Health

```
POST /api/profile
GET  /api/latest
```

## Goal Planner

```
POST /api/goals
GET  /api/goals
GET  /api/goals/latest
```

## Budget Analyzer

```
POST /api/budget
GET  /api/budget
GET  /api/budget/latest
```

---

# 📥 Sample Goal Request

```json
{
  "goal_name": "Laptop",
  "target_amount": 80000,
  "current_savings_for_goal": 20000,
  "timeline_months": 10,
  "monthly_saving_capacity": 5000
}
```

### Response

```json
{
  "remaining_amount": 60000,
  "required_monthly_saving": 6000,
  "saving_gap": 1000,
  "status": "Not Achievable Yet"
}
```

---

# 📥 Sample Budget Request

```json
{
  "monthly_income": 50000,
  "needs_expense": 26000,
  "wants_expense": 17000,
  "savings_investments": 7000
}
```

### Response

```json
{
  "ideal_needs": 25000,
  "ideal_wants": 15000,
  "ideal_savings": 10000,
  "needs_status": "Overspending",
  "wants_status": "Overspending",
  "savings_status": "Needs Improvement"
}
```

---

# 💡 How It Works

```
User Input
      │
      ▼
Flask REST API
      │
      ▼
Financial Calculations
      │
      ▼
SQLite Database
      │
      ▼
Dashboard Results
```

Every module follows the same workflow:

1. Validate user input
2. Perform financial calculations
3. Store results in SQLite
4. Return JSON responses
5. Update the dashboard

---

# 🎯 Learning Outcomes
Through this project, I gained hands-on experience with:

- Full-Stack Web Development
- REST API Design
- Flask Backend Development
- SQLite Database Management
- Authentication & Security
- Financial Data Modeling
- Clean UI Design

---

<img width="1194" height="912" alt="Screenshot 2026-07-20 233143" src="https://github.com/user-attachments/assets/4f717294-b011-4f7d-aef2-2315c79f5b97" />
<img width="1202" height="856" alt="Screenshot 2026-07-20 233333" src="https://github.com/user-attachments/assets/93e6d1f7-e765-4893-b4c6-750d1854647d" />
<img width="1563" height="744" alt="Screenshot 2026-07-20 232423" src="https://github.com/user-attachments/assets/48110d0e-397d-447b-9f5b-c96b2050e0dd" />
<img width="1546" height="787" alt="Screenshot 2026-07-20 232907" src="https://github.com/user-attachments/assets/4a876982-4a03-4c4d-acdd-09dce59dce12" />


## ⭐ If you found this project helpful, consider giving it a star!

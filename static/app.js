let authMode = "login";

const views = ["authView", "overviewView", "formView", "dashboardView", "goalView", "budgetView"];
const authView = document.querySelector("#authView");
const logoutBtn = document.querySelector("#logoutBtn");
const mainNav = document.querySelector("#mainNav");
const nameField = document.querySelector("#nameField");
const authError = document.querySelector("#authError");
const formError = document.querySelector("#formError");
const goalError = document.querySelector("#goalError");
const budgetError = document.querySelector("#budgetError");

function show(view) {
  views.forEach((id) => document.querySelector(`#${id}`).classList.toggle("hidden", id !== view));
  const isAuthed = view !== "authView";
  logoutBtn.classList.toggle("hidden", !isAuthed);
  mainNav.classList.toggle("hidden", !isAuthed);
  document.querySelectorAll("[data-view]").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === view);
  });
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}

function setAuthMode(nextMode) {
  authMode = nextMode;
  document.querySelector("#loginTab").classList.toggle("active", authMode === "login");
  document.querySelector("#registerTab").classList.toggle("active", authMode === "register");
  nameField.classList.toggle("hidden", authMode === "login");
  authError.textContent = "";
}

function money(value) {
  return `Rs. ${Number(value).toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;
}

function percent(value) {
  return `${Math.round(Number(value) * 100)}%`;
}

function renderList(selector, items) {
  const list = document.querySelector(selector);
  list.innerHTML = "";
  const safeItems = items && items.length ? items : ["Nothing major to flag right now."];
  safeItems.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    list.appendChild(li);
  });
}

function formPayload(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function renderDashboard(assessment) {
  const score = Number(assessment.financial_health_score);
  document.querySelector("#scoreValue").textContent = Math.round(score);
  document.querySelector("#scoreRing").style.setProperty("--score", `${score * 3.6}deg`);
  document.querySelector("#recommendationText").textContent = assessment.recommendation_text || "Your finances look balanced.";
  document.querySelector("#savingsRate").textContent = percent(assessment.savings_rate);
  document.querySelector("#emergencyFund").textContent = `${assessment.emergency_fund_months} months`;
  document.querySelector("#debtRatio").textContent = assessment.debt_ratio;
  document.querySelector("#investmentRatio").textContent = percent(assessment.investment_ratio);
  renderList("#strengthsList", assessment.strengths);
  renderList("#weaknessesList", assessment.weaknesses);
  renderList("#recommendationsList", assessment.recommendations);
  show("dashboardView");
}

function renderGoal(goal) {
  document.querySelector("#goalResult").classList.remove("hidden");
  document.querySelector("#goalName").textContent = goal.goal_name;
  document.querySelector("#goalStatus").textContent = goal.status;
  document.querySelector("#goalStatus").className = `status-pill ${goal.status === "Achievable" ? "good" : "warn"}`;
  document.querySelector("#goalTarget").textContent = money(goal.target_amount);
  document.querySelector("#goalRemaining").textContent = money(goal.remaining_amount);
  document.querySelector("#goalRequired").textContent = money(goal.required_monthly_saving);
  document.querySelector("#goalCapacity").textContent = money(goal.monthly_saving_capacity);
  document.querySelector("#goalGap").textContent = money(Math.max(goal.saving_gap, 0));
  document.querySelector("#goalRecommendation").textContent = goal.recommendation;
}

function setBar(actualId, idealId, actual, ideal, income) {
  const max = Math.max(income, actual, ideal, 1);
  document.querySelector(actualId).style.width = `${Math.min((actual / max) * 100, 100)}%`;
  document.querySelector(idealId).style.width = `${Math.min((ideal / max) * 100, 100)}%`;
}

function renderBudget(budget) {
  document.querySelector("#budgetResult").classList.remove("hidden");
  document.querySelector("#needsStatus").textContent = budget.needs_status;
  document.querySelector("#wantsStatus").textContent = budget.wants_status;
  document.querySelector("#savingsStatus").textContent = budget.savings_status;
  document.querySelector("#needsText").textContent = `Actual ${money(budget.needs_expense)} vs ideal ${money(budget.ideal_needs)}`;
  document.querySelector("#wantsText").textContent = `Actual ${money(budget.wants_expense)} vs ideal ${money(budget.ideal_wants)}`;
  document.querySelector("#savingsText").textContent = `Actual ${money(budget.savings_investments)} vs ideal ${money(budget.ideal_savings)}`;
  document.querySelector("#budgetRecommendation").textContent = budget.recommendation;
  setBar("#needsActualBar", "#needsIdealBar", budget.needs_expense, budget.ideal_needs, budget.monthly_income);
  setBar("#wantsActualBar", "#wantsIdealBar", budget.wants_expense, budget.ideal_wants, budget.monthly_income);
  setBar("#savingsActualBar", "#savingsIdealBar", budget.savings_investments, budget.ideal_savings, budget.monthly_income);
}

document.querySelector("#loginTab").addEventListener("click", () => setAuthMode("login"));
document.querySelector("#registerTab").addEventListener("click", () => setAuthMode("register"));
document.querySelector("#newAssessmentBtn").addEventListener("click", () => show("formView"));

document.querySelectorAll("[data-view]").forEach((button) => {
  button.addEventListener("click", () => show(button.dataset.view));
});

logoutBtn.addEventListener("click", async () => {
  await api("/api/logout", { method: "POST" });
  show("authView");
});

document.querySelector("#authForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  authError.textContent = "";
  const payload = {
    name: document.querySelector("#name").value,
    email: document.querySelector("#email").value,
    password: document.querySelector("#password").value,
  };

  try {
    await api(`/api/${authMode}`, { method: "POST", body: JSON.stringify(payload) });
    show("overviewView");
  } catch (error) {
    authError.textContent = error.message;
  }
});

document.querySelector("#financeForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  formError.textContent = "";
  try {
    const data = await api("/api/profile", { method: "POST", body: JSON.stringify(formPayload(event.target)) });
    renderDashboard(data.assessment);
  } catch (error) {
    formError.textContent = error.message;
  }
});

document.querySelector("#goalForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  goalError.textContent = "";
  try {
    const data = await api("/api/goals", { method: "POST", body: JSON.stringify(formPayload(event.target)) });
    renderGoal(data.goal);
  } catch (error) {
    goalError.textContent = error.message;
  }
});

document.querySelector("#budgetForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  budgetError.textContent = "";
  try {
    const data = await api("/api/budget", { method: "POST", body: JSON.stringify(formPayload(event.target)) });
    renderBudget(data.budget);
  } catch (error) {
    budgetError.textContent = error.message;
  }
});

async function boot() {
  const data = await api("/api/me");
  show(data.user ? "overviewView" : "authView");
}

boot();

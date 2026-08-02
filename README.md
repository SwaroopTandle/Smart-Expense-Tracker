# Smart-Expense-Tracker
# 💰 Smart Expense Tracker

A modern **Expense Management Application** built with **Python** and **FastAPI** that helps users efficiently manage personal finances through a clean, responsive dashboard and RESTful APIs. The application supports expense tracking, budgeting, spending analytics, and persistent local JSON storage without requiring a database.

---

## 📖 Project Overview

Smart Expense Tracker is a lightweight yet feature-rich personal finance management application designed to simplify expense tracking and budget management.

The application provides a modern web interface powered by a FastAPI backend, allowing users to manage daily expenses, monitor monthly budgets, analyze spending habits, and visualize financial insights through interactive charts.

Built entirely with **Python**, **FastAPI**, **HTML**, **CSS**, and **JavaScript**, the project demonstrates modern full-stack development while keeping deployment simple with JSON-based local storage.

---

## ✨ Features

### 💳 Expense Management

- Add new expenses
- Edit existing expenses
- Delete expenses
- Search expenses
- Filter by category
- Filter by date range
- Sort by amount, date, or category

### 📊 Dashboard

- Total Expenses
- Monthly Spending
- Total Transactions
- Remaining Budget
- Recent Activity
- Budget Progress Indicator


### 💰 Budget Management

- Monthly Budget Tracking
- Remaining Budget Calculation
- Category-wise Expense Breakdown

### 🎨 User Experience

- Responsive Design
- Dark & Light Mode
- Interactive Dashboard
- Modern UI Design

---

## 🛠 Tech Stack

### Backend

- Python
- FastAPI
- Pydantic
- Uvicorn

### Frontend

- HTML5
- CSS3
- JavaScript (ES6)

### Storage

- JSON File Storage

---

## 📂 Project Structure

```text
SmartExpenseTracker/
│
├── README.md
├── AI_NOTES.md
├── requirements.txt
├── .gitignore
├── LICENSE
│
├── src/
│   ├── main.py
│   ├── data/
│   ├── static/
│   └── templates/
│
└── tests/
    ├── conftest.py
    ├── test_api.py
    ├── test_expenses.py
    └── test_budget.py
```

---

## 🚀 Getting Started

### Clone the Repository

```bash
git clone https://github.com/your-username/SmartExpenseTracker.git
```

### Navigate to the Backend

```bash
cd SmartExpenseTracker/backend
```

### Create a Virtual Environment

```bash
python -m venv venv
```

### Activate the Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / macOS

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Application

```bash
uvicorn main:app --reload
```

---

## 🌐 Access the Application

| Service | URL |
|----------|-----|
| Web Application | http://localhost:8000 |
| Swagger API Docs | http://localhost:8000/docs |
| ReDoc Documentation | http://localhost:8000/redoc |

---

## 🔥 REST API Endpoints

| Method | Endpoint | Description |
|----------|-----------------------------|------------------------------|
| GET | `/api/categories` | Get all categories |
| GET | `/api/expenses` | Get all expenses |
| GET | `/api/expenses/{id}` | Get expense by ID |
| POST | `/api/expenses` | Add a new expense |
| PUT | `/api/expenses/{id}` | Update an expense |
| DELETE | `/api/expenses/{id}` | Delete an expense |
| GET | `/api/totals` | Get expense summary |
| GET | `/api/budget` | Get monthly budget |
| PUT | `/api/budget` | Update monthly budget |
| GET | `/api/analytics/monthly` | Monthly analytics |
| GET | `/api/analytics/daily` | Daily analytics |

---

## 🏗 Application Architecture

```text
User
   │
   ▼
Frontend (HTML • CSS • JavaScript)
   │
   ▼
FastAPI REST API
   │
   ▼
Pydantic Validation
   │
   ▼
JSON File Storage
```

---

## 🎯 Learning Outcomes

This project demonstrates practical experience in:

- REST API Development
- FastAPI Framework
- Python Backend Development
- CRUD Operations
- Pydantic Data Validation
- JSON Data Persistence
- Responsive Frontend Development
- Client-Server Communication
- Data Visualization
- Budget Management
- Software Architecture

---

## 🚀 Future Enhancements

- JWT Authentication
- User Login & Registration
- SQLite/PostgreSQL Integration
- CSV Export
- PDF Reports
- Docker Support
- Cloud Deployment
- Email Notifications
- Recurring Expenses
- AI-Powered Expense Insights

---

## 💡 Design Decisions

- Built using **Python** and **FastAPI** for high-performance REST API development.
- Uses **Pydantic** for robust request validation.
- Stores data locally using **JSON**, eliminating the need for a database.
- Interactive analytics powered by **Chart.js**.
- Fully responsive UI built with **HTML**, **CSS**, and **JavaScript**.
- Automatic API documentation provided by **Swagger UI** and **ReDoc**.

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a new feature branch
3. Commit your changes
4. Push the branch
5. Open a Pull Request



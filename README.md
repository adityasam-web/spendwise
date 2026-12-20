# SpendWise – Smart Expense Tracker

SpendWise is a medium-level personal finance web application. Users can register, sign in, record income and expenses, view their balance, and review spending by category.

## Features
- User registration and login with hashed passwords
- Personal dashboard with income, expenses and current balance
- Add income and expense transactions
- Delete transactions
- Category-wise expense summary
- Responsive interface for laptop and mobile
- SQLite database created automatically

## Technology
- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask
- Database: SQLite

## Run in VS Code

1. Install Python 3.10 or newer.
2. Extract the ZIP and open the `SpendWise` folder in VS Code.
3. Open the terminal in VS Code.
4. Create and activate a virtual environment:

   **Windows**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

5. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
6. Start the application:
   ```bash
   python app.py
   ```
7. Open `http://127.0.0.1:5000` in Chrome.

The `spendwise.db` database is created automatically when you start the app. Register a new account to begin.

## Project structure
```text
SpendWise/
├── app.py
├── requirements.txt
├── README.md
├── static/
│   ├── style.css
│   └── script.js
└── templates/
    ├── base.html
    ├── login.html
    ├── register.html
    └── dashboard.html
```

## GitHub description
A responsive personal finance tracker built with Flask that helps users manage income, expenses, budgets and spending categories.

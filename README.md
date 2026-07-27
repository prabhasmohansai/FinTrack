# Antigravity Finance - Personal Expense Tracker & Budget Management Website

Welcome to **Antigravity Finance**, a professional, modern, and high-performance Personal Expense Tracker and Budget Management Website. Built using a robust Flask (Python) backend and a responsive, glassmorphic Bootstrap 5 frontend, the platform integrates standard financial auditing with custom-designed Data Structures and Algorithms (DSA).

---

## 🚀 Key Features

* **User Authentication & Session Security**: Secure registration, login, logout, and profile management using `Flask-Login` and `Flask-WTF` forms.
* **Financial Record Management (CRUD)**: Complete tracking of cash inflows (Incomes) and outflows (Expenses) with editable parameters and descriptions.
* **Category Budgeting**: Monthly limits set per category with real-time budget utilization progress bars.
* **Dynamic Budget Alerts & Milestones**: Expense submissions automatically query active budget limits, generating notifications and warning flags when limits are exceeded. Savings goals trigger congratulatory notifications upon achieving targets.
* **Global Undo System**: A session-backed LIFO stack allows users to "Undo" their last action, reversing transaction insertions or deletions.
* **Comprehensive Analytics & Exports**: Clean visual Doughnut, Bar, and Pie charts using `Chart.js`. Export complete data reports to structured CSV or custom styled PDFs using `ReportLab`.
* **Dark & Light Mode**: Seamless UI styling toggle with local storage persistence and dynamic Chart.js canvas redraw updates.

---

## 🛠️ Tech Stack

* **Backend Framework**: Python 3, Flask
* **Database & ORM**: MySQL (production-ready) / SQLite (local testing fallback) using Flask-SQLAlchemy ORM
* **Authentication**: Flask-Login (session-based)
* **Form Validation & Security**: Flask-WTF (CSRF protection, email checking, password match) & Flask-Bcrypt (password hashing)
* **Reporting & Exports**: CSV standard library & ReportLab (PDF)
* **Frontend styling**: HTML5, Vanilla CSS3 (Custom properties), Bootstrap 5, Bootstrap Icons, Chart.js

---

## 📂 MVC Folder Structure

```text
ExpenseTracker/
│── app.py                   # Main Application Entrypoint & factory setup
│── config.py                # Environment configuration class
│── requirements.txt         # Project python dependencies
│── database.sql             # MySQL DDL setup script
│── README.md                # Comprehensive documentation
│── .gitignore               # Ignored version control paths
│── .env.example             # Local environment configurations template
│
├── models/                  # Database Schemas (SQLAlchemy ORM)
│   ├── __init__.py          # Shared db initialization
│   ├── user.py              # User account structure & hashing
│   ├── income.py            # Earnings tracking structure
│   ├── expense.py           # Expenditures tracking structure
│   ├── budget.py            # Monthly category limits
│   ├── savings.py           # Savings target milestones
│   └── notification.py      # Notifications log
│
├── routes/                  # Controllers & Views
│   ├── auth.py              # Auth routes & profile editing controller
│   ├── dashboard.py         # Summary stats, Undo handler & notification queue loader
│   ├── income.py            # Income CRUD & binary search amount filter
│   ├── expense.py           # Expense CRUD, budget ceiling comparison checks
│   ├── budget.py            # Budgets lists & progress trackers
│   ├── savings.py           # Savings milestones & contribution logs
│   ├── reports.py           # Reports generator & export downloads
│   └── forms.py             # WTForms validator configurations
│
├── algorithms/              # Custom Data Structures & Algorithms
│   ├── ds_stack.py          # LIFO Stack for undo tracking
│   ├── ds_queue.py          # FIFO Queue with O(1) front pointer for notifications
│   ├── sorting.py           # O(N log N) Stable Merge Sort
│   └── searching.py         # O(log N) Binary Search by amount
│
├── templates/               # Jinja2 Layout Templates
│   ├── base.html            # Global header/footer outline, alerts & scripts
│   ├── dashboard.html       # Visual dashboard cards & charts
│   ├── profile.html         # User settings
│   ├── auth/                # Login & registration views
│   ├── income/              # Incomes index & form sheets
│   ├── expense/             # Expenses index & form sheets
│   ├── budget/              # Budgets index & form sheets
│   ├── savings/             # Savings goals index & form sheets
│   └── reports/             # Analytics, transaction lists & exports
│
├── static/                  # Static assets
│   ├── css/
│   │   └── custom.css       # Light/Dark mode styling system (Glassmorphism)
│   ├── js/
│   │   ├── main.js          # Theme selector, localStorage, auto-fade timers
│   │   └── charts.js        # Responsive Chart.js configurations
│   ├── images/
│   └── uploads/
│
├── utils/                   # Helpers
│   └── export.py            # CSV and ReportLab PDF document constructors
│
└── instance/                # Instance-specific databases (SQLite)
```

---

## 🧠 Manually Implemented DSA Concepts

To fulfill core performance requirements, four algorithms have been implemented from scratch in the `/algorithms` folder and integrated directly into backend routing controllers:

### 1. Stack (Undo Last Action)
* **Concept**: Last-In, First-Out (LIFO).
* **Location**: [algorithms/ds_stack.py](file:///c:/Users/prabh/OneDrive/Desktop/forappapp/algorithms/ds_stack.py)
* **Integration**: When a user adds or deletes a transaction, the action's recovery metadata (e.g. details for deletion or restoration) is pushed onto a session-backed action stack. The `/undo` route in [routes/dashboard.py](file:///c:/Users/prabh/OneDrive/Desktop/forappapp/routes/dashboard.py) instantiates this Stack, pops the last item in $O(1)$ time, and performs the reverse query in the database.

### 2. Queue (Notification System)
* **Concept**: First-In, First-Out (FIFO).
* **Location**: [algorithms/ds_queue.py](file:///c:/Users/prabh/OneDrive/Desktop/forappapp/algorithms/ds_queue.py)
* **Integration**: Unread notifications are fetched from the database and loaded into our custom Queue structure in [routes/dashboard.py](file:///c:/Users/prabh/OneDrive/Desktop/forappapp/routes/dashboard.py). To optimize performance, the custom Queue maintains an internal `head` index pointer. This avoids $O(N)$ index-shifting costs when items are dequeued, ensuring true $O(1)$ dequeues.

### 3. Merge Sort (Chronological sorting)
* **Concept**: Stable $O(N \log N)$ Divide-and-Conquer sort.
* **Location**: [algorithms/sorting.py](file:///c:/Users/prabh/OneDrive/Desktop/forappapp/algorithms/sorting.py)
* **Integration**: Used throughout [routes/dashboard.py](file:///c:/Users/prabh/OneDrive/Desktop/forappapp/routes/dashboard.py), [routes/income.py](file:///c:/Users/prabh/OneDrive/Desktop/forappapp/routes/income.py), and [routes/expense.py](file:///c:/Users/prabh/OneDrive/Desktop/forappapp/routes/expense.py) to sort transaction arrays chronologically or by amount before rendering. Since it is stable, it preserves the database's original relative order for items sharing identical timestamps.

### 4. Binary Search (Transaction Dollar Lookup)
* **Concept**: $O(\log N)$ search on sorted arrays.
* **Location**: [algorithms/searching.py](file:///c:/Users/prabh/OneDrive/Desktop/forappapp/algorithms/searching.py)
* **Integration**: In the Income and Expense index screens, a search box labeled "Search Exact Amount" is provided. When triggered, the backend fetches the user's records, sorts them by amount ascending using our `merge_sort` ($O(N \log N)$), and runs `binary_search_by_amount` ($O(\log N)$) to find the exact record index and highlight it.

---

## 🔧 Installation & Local Setup

### 1. Clone the project and navigate into it
```bash
cd ExpenseTracker
```

### 2. Install dependencies
Ensure Python 3 is installed. Run:
```bash
pip install -r requirements.txt
```

### 3. Setup environment variables
Create a `.env` file in the root directory by copying the example template:
```bash
copy .env.example .env
```
Open `.env` and fill in your configurations:
* To run **MySQL**: set your DB credentials (`DB_USER`, `DB_PASSWORD`, `DB_NAME`). Keep `USE_SQLITE=false`. Ensure you run the `database.sql` script inside your MySQL client to initialize the tables.
* To run **SQLite** immediately out-of-the-box (no setup required): set `USE_SQLITE=true`.

### 4. Initialize Database Tables
If you are using SQLite or setting up fresh tables, run this inside python to generate the schema:
```python
from app import create_app
from models import db
app = create_app()
with app.app_context():
    db.create_all()
```

### 5. Run the web application
```bash
python app.py
```
Open your browser and navigate to `http://127.0.0.1:5000` to access the website.

# TrackYourArtha 📊💰

> A modern full-stack subscription management and financial tracking application designed to help you monitor recurring expenses, manage renewal dates, and optimize spending.

---

## 📁 Project Structure

```text
TrackYourArtha/
├── backend/                  # FastAPI Python backend
│   ├── app/
│   │   ├── routes/           # API route controllers (subscriptions, etc.)
│   │   ├── config.py         # Application settings & environment config
│   │   ├── database.py       # SQLAlchemy engine & session setup
│   │   ├── main.py           # FastAPI application entry point
│   │   ├── models.py         # Database ORM models
│   │   ├── schemas.py        # Pydantic request/response schemas
│   │   └── services.py       # Business logic & query operations
│   ├── .env.example          # Sample environment variables for backend
│   └── requirements.txt      # Python backend dependencies
├── frontend/                 # Client application
│   ├── public/               # Static assets
│   ├── src/
│   │   ├── assets/           # Media & icons
│   │   ├── components/       # Reusable UI components
│   │   ├── pages/            # View pages / screens
│   │   ├── services/         # API integration services
│   │   ├── styles/           # CSS / stylesheets
│   │   └── utils/            # Helper utilities
│   └── .env.example          # Sample environment variables for frontend
├── docs/                     # Project documentation & guides
├── .gitignore                # Git ignore rules
└── README.md                 # Project documentation
```

---

## 🛠️ Tech Stack

- **Backend**: [FastAPI](https://fastapi.tiangolo.com/), [SQLAlchemy](https://www.sqlalchemy.org/), [Pydantic](https://docs.pydantic.dev/), [PyMySQL](https://pymysql.readthedocs.io/), [Uvicorn](https://www.uvicorn.org/)
- **Database**: MySQL
- **Frontend**: React / Modern Web Interface

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- MySQL Server (running locally or remotely)
- Node.js & npm (for frontend)
- Git

---

### Backend Setup

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Windows (PowerShell)
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # Linux/macOS
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   Update `.env` with your MySQL database credentials:
   ```env
   DATABASE_URL=mysql+pymysql://<user>:<password>@localhost:3306/<database_name>
   ```

5. **Run the development server:**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   - API Base URL: `http://localhost:8000`
   - Interactive Swagger Docs: `http://localhost:8000/docs`
   - Redoc: `http://localhost:8000/redoc`

---

### Frontend Setup

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   ```

---

## 📌 API Endpoints Overview

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health status |
| `GET` | `/api/subscriptions/` | List all subscriptions |
| `POST` | `/api/subscriptions/` | Create a new subscription |
| `GET` | `/api/subscriptions/{id}` | Get subscription by ID |
| `PUT` | `/api/subscriptions/{id}` | Update subscription details |
| `DELETE` | `/api/subscriptions/{id}` | Delete subscription |
| `GET` | `/api/subscriptions/dashboard/summary` | Analytics & spend breakdown |

---

## 🛡️ License

This project is licensed under the MIT License.

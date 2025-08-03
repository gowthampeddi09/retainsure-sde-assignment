# 🛠 Refactoring the Legacy User Management API

This document outlines major changes made to the legacy user management API to improve its security, maintainability, and reliability.

---

## Setup

1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
    or 
    ```bash
     py -m pip install -r requirements.txt
     ```

2.  Initialize the database:
    ```bash
    python init_db.py
    ```

## Running the Application

```bash
python run.py
```
The API will be available at `http://127.0.0.1:5009`.

## Running Tests

```bash
pytest
```

## 1. Major Issues Identified

The original codebase had several critical problems:

- **Security: SQL Injection**  
  F-strings were used to construct queries directly from user input, making it vulnerable to injection.

- **Security: Plaintext Passwords**  
  Passwords were stored and transmitted without hashing.

- **Poor Code Organization**  
  All logic lived inside a single `app.py`, violating separation of concerns.

- **Incorrect API Practices**  
  - Responses were plain text instead of JSON.  
  - HTTP status codes were misused (`200 OK` for errors).  
  - No error handling for missing input or server errors.

- **Unsafe Database Management**  
  Global connection object was not thread-safe.

---

## 2. Changes Made & Justification

To address these flaws, the project was refactored with best practices:

- **Eliminated SQL Injection**  
  Used parameterized queries: `cursor.execute("...", (param1, param2))`.

- **Implemented Password Hashing**  
  `werkzeug.security.generate_password_hash` and `check_password_hash` were added to safely store and verify passwords.

- **Restructured Application**  
  - **Factory Pattern** via `create_app()` in `app/__init__.py`.  
  - Modular architecture:
    - `app/routes.py`: All API endpoints via **Blueprints**  
    - `app/db.py`: Per-request database connection via Flask `g`  
    - `app/models.py`: `User` class with encapsulated logic

- **Improved API Output**  
  - Consistent **JSON responses**  
  - Proper **status codes** (`201`, `400`, `404`, `401`)  
  - Input validation added for all POST/PUT routes

- **Added Unit Tests**  
  - Used `pytest` framework  
  - Created `tests/test_api.py` with full request lifecycle coverage

---

## 3. Assumptions and Trade-offs

- **Framework**: Retained Python + Flask for efficiency and continuity  
- **Database**: Continued with SQLite for local development  
- **Authentication**: `/login` endpoint validates but avoids session management (e.g. JWT), as per constraints

---

## 4. If Given More Time

- Implement full ORM with **SQLAlchemy**
- Add configuration profiles (`dev`, `prod`, `test`)
- Expand test coverage
- Dockerize the app for portability
- Create OpenAPI/Swagger documentation

---

## 5. AI Usage

- **Tool Used**: Gemini
- **Purpose:** While my primary experience lies in Node.js, this project was implemented using Flask. To streamline my learning process and better understand the associated libraries and framework structure, I utilized AI support where needed. Additionally, as testing is not my core area of expertise, I leveraged AI assistance to validate and ensure accurate functionality throughout the application.
---
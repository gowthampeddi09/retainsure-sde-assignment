# URL Shortener Implementation

This document outlines the architecture, concurrency mechanisms, and trade-offs involved in building a lightweight URL shortening service using Python.

---

## Setup

### 1. Install Dependencies
First, install the required packages and the project in editable mode so that tests can find the `app` module.
```bash
# Install dependencies from the requirements file
pip install -r requirements.txt

# Install the project in editable mode
pip install -e . 
```
or 
```bash
py -m pip install -e .
```


## Running the Application

```bash
# The command provided in the original README
python -m flask --app app.main run
```
The API will be available at `http://127.0.0.1:5009`.

## Running Tests

```bash
pytest
```
## Approach & Architecture

The application was built using a modular design that enforces clear separation of concerns:

- **`main.py`** – Acts as the Controller  
  Handles HTTP routing and integrates various components for request processing.

- **`models.py`** – Serves as the Data Layer  
  Implements an in-memory dictionary (`url_mappings`) as a temporary database to store URL-to-shortcode mappings.

- **`utils.py`** – Provides Utility Functions  
  Includes helper functions for:
  - URL validation
  - Shortcode generation  
  Keeps `main.py` and `models.py` clean and focused.

---

## Concurrency Handling

To ensure thread-safe access to the shared data structure:

- A global dictionary `url_mappings` is used for storing shortcodes.
- Python’s `threading.Lock` is applied to prevent race conditions.
- Each read/write operation is enclosed in a lock context:
  ```python
  with storage_lock:
      # Safe access to url_mappings

## 5. AI Usage

- **Tool Used**: Gemini
- **Purpose:** While my primary experience lies in Node.js, this project was implemented using Flask. To streamline my learning process and better understand the associated libraries and framework structure, I utilized AI support where needed. Additionally, as testing is not my core area of expertise, I leveraged AI assistance to validate and ensure accurate functionality throughout the application.
---
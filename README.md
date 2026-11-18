# ShareTools: Community Workshop & Tool Lending Database (PM3)

* **Author:** Jon Calhoun (`calhounj34@lsus.edu`)
* **DBMS:** SQLite 3 (using Python 3.10+ standard library `sqlite3` DBAPI driver)
* **Language & Interface:** Python 3 Desktop GUI (`tkinter` / `ttk`)

## 1. Repository Structure
* `src/` — Python application source code (`config.py`, `db.py`, `main.py`).
* `sql/` — SQLite database scripts (`schema.sql`, `data.sql`, `queries.sql`, `tests.sql`).
* `docs/` — Milestone 3 report (`PM3.pdf`).
* `config.example` — Environment variable template for database configuration.

## 2. Setup & Running from a Fresh Clone
No third-party pip packages are required; the application runs completely on Python 3's built-in `sqlite3` and `tkinter` libraries.

1. **Clone the repository and enter the project folder:**
   ```bash
   git clone <your-repo-url>
   cd ShareTools
   ```

2. **Configure environment variables:**
   Copy `config.example` to `.env` (optional—defaults to `sharetools.db` if `.env` is omitted):
   ```bash
   cp config.example .env
   ```

3. **Build and seed the SQLite database (in exact order):**
   ```bash
   sqlite3 sharetools.db < sql/schema.sql
   sqlite3 sharetools.db < sql/data.sql
   ```
   *(Alternatively, when starting the Python app, click **"Initialize / Reset DB (schema + data)"** in the top toolbar to build `sharetools.db` from the scripts.)*

4. **Start the Desktop GUI Application:**
   ```bash
   python src/main.py
   ```
   *(On macOS/Linux, use `python3 src/main.py`.)*

5. **Reach the First Operation:**
   When the window opens, it lands directly on **Tab 1: Tools & Maintenance** (Operation 2: Search Tool Catalog). Leave the search box blank or enter `Drill` and click **Search Catalog** to view available inventory.

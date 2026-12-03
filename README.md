# ShareTools — Community Tool Library & Makerspace Management System

**Course:** CSC 315 – Database Management Systems (Fall 2026)  
**Instructor:** Dr. Arif Arman  
**Author:** Jon Michael Calhoun

## Overview
ShareTools is a desktop database application built with Python (`tkinter` + `sqlite3`) for managing a community tool lending library, shared workbench stations, and DIY skills workshops.

## Project Structure
```text
ShareTools/
├── .env.example          # Sample environment configuration
├── .gitignore            # Excludes local .db, .env, and IDE caches
├── README.md             # Setup and usage instructions
├── sql/
│   ├── schema.sql        # Relational schema with PK, FK, UNIQUE, and CHECK constraints
│   ├── data.sql          # Initial seed records
│   ├── queries.sql       # Parameterized SQL operations (Q1–Q12)
│   └── tests.sql         # Integrity and constraint verification tests
└── src/
    ├── config.py         # Configuration and path loader
    ├── db.py             # Data-access layer with transaction & error handling
    └── main.py           # Tkinter desktop GUI and input validation
```

## How to Run
1. Ensure **Python 3.10+** is installed (`tkinter` and `sqlite3` are included in the standard library).
2. *(Optional)* Copy `.env.example` to `.env` to customize file paths.
3. From the project root directory, run:
   ```bash
   python src/main.py
   ```
4. Click **Initialize / Reset DB** in the top-right corner on first launch to create `sharetools.db` from `sql/schema.sql` and `sql/data.sql`.

import os
import re
import sqlite3
from pathlib import Path
from config import CONFIG


class DatabaseError(Exception):
    """User-friendly error raised when a database or business rule check fails."""


class ShareToolsDB:
    def __init__(self, db_path: str | None = None, queries_path: str | None = None):
        self.db_path = db_path or CONFIG["DB_PATH"]
        self.queries_path = queries_path or CONFIG["QUERIES_PATH"]
        self.queries = self._load_queries()

    def _load_queries(self) -> dict[str, str]:
        q_file = Path(self.queries_path)
        if not q_file.exists():
            raise DatabaseError(
                f"SQL queries file not found at '{q_file}'. Check QUERIES_PATH in .env."
            )
        text = q_file.read_text(encoding="utf-8")
        queries: dict[str, str] = {}
        current_label = None
        buffer: list[str] = []

        for line in text.splitlines():
            match = re.match(r"^--\s*(Q\d+[a-z]?)\s*:", line.strip())
            if match:
                if current_label and buffer:
                    queries[current_label] = "\n".join(buffer).strip()
                current_label = match.group(1)
                buffer = []
            elif current_label and not line.strip().startswith("--"):
                buffer.append(line)

        if current_label and buffer:
            queries[current_label] = "\n".join(buffer).strip()
        return queries

    def get_connection(self) -> sqlite3.Connection:
        db_file = Path(self.db_path)
        if not db_file.parent.exists():
            raise DatabaseError(
                f"Database directory does not exist: '{db_file.parent}'. Check DB_PATH in .env."
            )
        if not db_file.exists():
            raise DatabaseError(
                f"Database file not found at '{db_file}'. Check DB_PATH in .env or click 'Initialize / Reset DB'."
            )
        try:
            conn = sqlite3.connect(str(db_file))
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            return conn
        except sqlite3.Error as exc:
            raise DatabaseError(
                f"Failed to connect to SQLite database at '{db_file}' (check DB_PATH in .env): {exc}"
            ) from exc

    def initialize_database(self) -> str:
        schema_file = Path(CONFIG["SCHEMA_PATH"])
        data_file = Path(CONFIG["DATA_PATH"])
        if not schema_file.exists() or not data_file.exists():
            raise DatabaseError(
                "Missing sql/schema.sql or sql/data.sql. Check SCHEMA_PATH and DATA_PATH in .env."
            )
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.executescript(schema_file.read_text(encoding="utf-8"))
            conn.executescript(data_file.read_text(encoding="utf-8"))
            conn.commit()
            conn.close()
            return f"Database initialized cleanly from schema.sql and data.sql at {os.path.basename(self.db_path)}."
        except sqlite3.Error as exc:
            raise DatabaseError(f"Database initialization failed: {exc}") from exc

    def _translate_integrity_error(self, exc: sqlite3.IntegrityError, context: str = "") -> str:
        msg = str(exc)
        if "UNIQUE constraint failed" in msg:
            field = msg.split(":")[-1].strip()
            return f"Duplicate value error: a record with that {field} already exists."
        if "FOREIGN KEY constraint failed" in msg:
            return f"Reference error: {context or 'referenced ID does not exist in the database'}."
        if "CHECK constraint failed" in msg:
            return f"Validation constraint failed in database: {context or msg}."
        if "NOT NULL constraint failed" in msg:
            field = msg.split(":")[-1].strip()
            return f"Missing required database field: {field}."
        return f"Database constraint error: {msg}"

    def register_member(
        self,
        user_id: int,
        username: str,
        email: str,
        full_name: str,
        phone: str,
        account_status: str,
        skills: str,
        dues_month: str,
    ) -> str:
        conn = self.get_connection()
        try:
            with conn:
                conn.execute(
                    self.queries["Q1"],
                    (user_id, username, email, full_name, phone, account_status, skills, dues_month),
                )
            return f"Member {user_id} ({full_name}) registered successfully with status '{account_status}'."
        except sqlite3.IntegrityError as exc:
            raise DatabaseError(
                self._translate_integrity_error(
                    exc, "check user_id, username, email uniqueness, or dues month format (YYYY-MM)"
                )
            ) from exc
        finally:
            conn.close()

    def search_tools(self, keyword: str) -> tuple[list[str], list[tuple]]:
        pattern = f"%{keyword.strip()}%"
        conn = self.get_connection()
        try:
            cur = conn.execute(self.queries["Q2"], (pattern, pattern))
            cols = [desc[0] for desc in cur.description]
            rows = [tuple(row) for row in cur.fetchall()]
            return cols, rows
        except sqlite3.Error as exc:
            raise DatabaseError(f"Tool search failed: {exc}") from exc
        finally:
            conn.close()

    def create_loan(
        self,
        loan_id: int,
        copy_id: int,
        member_id: int,
        staff_id: int,
        checkout_date: str,
        due_date: str,
    ) -> str:
        conn = self.get_connection()
        try:
            with conn:
                member_row = conn.execute(
                    "SELECT account_status FROM User_Account WHERE user_id = ?;", (member_id,)
                ).fetchone()
                if member_row is None:
                    raise DatabaseError(f"No member found with ID {member_id}.")
                if member_row["account_status"] != "Active":
                    raise DatabaseError(
                        f"Member {member_id} has status '{member_row['account_status']}' and cannot borrow tools."
                    )

                count_row = conn.execute(self.queries["Q3c"], (member_id,)).fetchone()
                if count_row and count_row["active_loans"] >= 5:
                    raise DatabaseError(
                        f"Member {member_id} already has 5 active loans (maximum allowed)."
                    )

                copy_row = conn.execute(
                    "SELECT status FROM Tool_Copy WHERE copy_id = ?;", (copy_id,)
                ).fetchone()
                if copy_row is None:
                    raise DatabaseError(f"No physical tool copy found with ID {copy_id}.")
                if copy_row["status"] != "Available":
                    raise DatabaseError(
                        f"Tool copy {copy_id} is currently '{copy_row['status']}' and cannot be checked out."
                    )

                conn.execute(
                    self.queries["Q3"],
                    (loan_id, copy_id, member_id, staff_id, checkout_date, due_date),
                )
                conn.execute(self.queries["Q3b"], (copy_id,))

            return f"Loan {loan_id} recorded: Copy {copy_id} checked out to Member {member_id}, due {due_date}."
        except sqlite3.IntegrityError as exc:
            raise DatabaseError(
                self._translate_integrity_error(
                    exc, "check that loan_id is unique and staff_id/member_id/copy_id exist"
                )
            ) from exc
        finally:
            conn.close()

    def flag_tool_maintenance(self, copy_id: int) -> str:
        conn = self.get_connection()
        try:
            with conn:
                cur = conn.execute(self.queries["Q6"], (copy_id,))
                if cur.rowcount == 0:
                    raise DatabaseError(f"No tool copy found with ID {copy_id}.")
            return f"Tool copy {copy_id} status updated to 'In Maintenance'."
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to update tool copy status: {exc}") from exc
        finally:
            conn.close()

    def reserve_workbench(
        self,
        reservation_id: int,
        bench_id: int,
        member_id: int,
        res_date: str,
        start_hour: int,
        end_hour: int,
    ) -> str:
        conn = self.get_connection()
        try:
            with conn:
                overlap = conn.execute(
                    """
                    SELECT reservation_id FROM Reservation
                    WHERE bench_id = ? AND res_date = ?
                      AND NOT (end_hour <= ? OR start_hour >= ?);
                    """,
                    (bench_id, res_date, start_hour, end_hour),
                ).fetchone()
                if overlap:
                    raise DatabaseError(
                        f"Workbench {bench_id} is already reserved during that time window on {res_date} (Reservation {overlap['reservation_id']})."
                    )

                conn.execute(
                    self.queries["Q7"],
                    (reservation_id, bench_id, member_id, res_date, start_hour, end_hour),
                )
            return f"Reservation {reservation_id} confirmed for Bench {bench_id} on {res_date} ({start_hour}:00-{end_hour}:00)."
        except sqlite3.IntegrityError as exc:
            raise DatabaseError(
                self._translate_integrity_error(
                    exc, "verify bench_id and member_id exist and hours are between 8 and 21"
                )
            ) from exc
        finally:
            conn.close()

    def get_overdue_tools(self, as_of_date: str) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(self.queries["Q8"], (as_of_date,))
            cols = [desc[0] for desc in cur.description]
            rows = [tuple(row) for row in cur.fetchall()]
            return cols, rows
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to run overdue tools report: {exc}") from exc
        finally:
            conn.close()

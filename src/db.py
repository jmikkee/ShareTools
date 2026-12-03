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

    def list_members(self) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(
                "SELECT user_id, username, full_name, role, account_status, dues_paid_month, "
                "printf('$%.2f', fine_balance) AS fine_balance FROM User_Account ORDER BY user_id;"
            )
            return [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load member list: {exc}") from exc
        finally:
            conn.close()

    def list_copies(self) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(
                "SELECT tc.copy_id, t.tool_name, tc.serial_number, tc.status, tc.condition_notes "
                "FROM Tool_Copy tc JOIN Tool t ON tc.tool_id = t.tool_id ORDER BY tc.copy_id;"
            )
            return [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load tool copies: {exc}") from exc
        finally:
            conn.close()

    def list_active_loans(self) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(
                "SELECT l.loan_id, l.copy_id, t.tool_name, u.full_name AS borrower, "
                "l.checkout_date, l.due_date "
                "FROM Loan l JOIN Tool_Copy tc ON l.copy_id = tc.copy_id "
                "JOIN Tool t ON tc.tool_id = t.tool_id "
                "JOIN User_Account u ON l.member_id = u.user_id "
                "WHERE l.return_date IS NULL ORDER BY l.loan_id;"
            )
            return [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load active loans: {exc}") from exc
        finally:
            conn.close()

    def list_workbenches(self) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(
                "SELECT bench_id, station_name, zone, "
                "CASE WHEN has_power = 1 THEN 'Yes' ELSE 'No' END AS power_available "
                "FROM Workbench ORDER BY bench_id;"
            )
            return [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load workbenches: {exc}") from exc
        finally:
            conn.close()
    def list_reservations(self) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(
                "SELECT r.reservation_id, w.station_name, u.full_name AS member, "
                "r.res_date, r.start_hour, r.end_hour "
                "FROM Reservation r JOIN Workbench w ON r.bench_id = w.bench_id "
                "JOIN User_Account u ON r.member_id = u.user_id ORDER BY r.reservation_id;"
            )
            return [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load reservations: {exc}") from exc
        finally:
            conn.close()

    def list_classes(self) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(
                "SELECT wc.class_id, wc.title, u.full_name AS instructor, wc.class_date, "
                "wc.start_time, wc.max_capacity, wc.status "
                "FROM Workshop_Class wc JOIN User_Account u ON wc.instructor_id = u.user_id "
                "ORDER BY wc.class_id;"
            )
            return [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load workshop classes: {exc}") from exc
        finally:
            conn.close()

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
                if member_row is not None and member_row["account_status"] != "Active":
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
                if copy_row is not None and copy_row["status"] != "Available":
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

    def schedule_class(
            self,
            class_id: int,
            title: str,
            required_skill: str,
            instructor_id: int,
            class_date: str,
            start_time: str,
            max_capacity: int,
    ) -> str:
        conn = self.get_connection()
        try:
            with conn:
                inst = conn.execute(
                    "SELECT role FROM User_Account WHERE user_id = ?;", (instructor_id,)
                ).fetchone()
                if inst is not None and inst["role"] not in ("Instructor", "Staff"):
                    raise DatabaseError(
                        f"User {instructor_id} has role '{inst['role']}' and cannot lead a workshop class."
                    )
                conn.execute(
                    self.queries["Q4"],
                    (class_id, title, required_skill, instructor_id, class_date, start_time, max_capacity),
                )
            return f"Workshop class {class_id} ('{title}') scheduled on {class_date} at {start_time}."
        except sqlite3.IntegrityError as exc:
            raise DatabaseError(
                self._translate_integrity_error(
                    exc, "check that class_id is unique, instructor_id exists, and max_capacity > 0"
                )
            ) from exc
        finally:
            conn.close()

    def enroll_member(self, class_id: int, member_id: int) -> str:
        conn = self.get_connection()
        try:
            with conn:
                cls_row = conn.execute(
                    "SELECT max_capacity, status FROM Workshop_Class WHERE class_id = ?;",
                    (class_id,),
                ).fetchone()
                if cls_row is not None:
                    if cls_row["status"] == "Cancelled":
                        raise DatabaseError(f"Class {class_id} is cancelled and closed to enrollment.")
                    enrolled = conn.execute(
                        "SELECT COUNT(*) AS cnt FROM Class_Enrollment WHERE class_id = ?;",
                        (class_id,),
                    ).fetchone()["cnt"]
                    if enrolled >= cls_row["max_capacity"]:
                        raise DatabaseError(
                            f"Class {class_id} is full ({enrolled}/{cls_row['max_capacity']} seats taken)."
                        )
                conn.execute(self.queries["Q5"], (class_id, member_id))
            return f"Member {member_id} enrolled in workshop class {class_id}."
        except sqlite3.IntegrityError as exc:
            raise DatabaseError(
                self._translate_integrity_error(
                    exc, "verify class_id and member_id exist and member is not already enrolled"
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
            return f"Tool copy {copy_id} status updated to 'In Maintenance' (1 row affected)."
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
            cur = conn.execute(self.queries["Q8"], (as_of_date, as_of_date))
            cols = [desc[0] for desc in cur.description]
            rows = [tuple(row) for row in cur.fetchall()]
            return cols, rows
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to run overdue tools report: {exc}") from exc
        finally:
            conn.close()

    def get_member_profile(self, member_id: int) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(self.queries["Q9"], (member_id,))
            cols = [desc[0] for desc in cur.description]
            rows = [tuple(row) for row in cur.fetchall()]
            return cols, rows
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load member profile: {exc}") from exc
        finally:
            conn.close()

    def get_financial_summary(self, billing_month: str) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(self.queries["Q10"], (billing_month, billing_month, billing_month))
            cols = [desc[0] for desc in cur.description]
            rows = [tuple(row) for row in cur.fetchall()]
            return cols, rows
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load financial summary: {exc}") from exc
        finally:
            conn.close()


    def get_class_attendance(self) -> tuple[list[str], list[tuple]]:
        conn = self.get_connection()
        try:
            cur = conn.execute(self.queries["Q11"])
            cols = [desc[0] for desc in cur.description]
            rows = [tuple(row) for row in cur.fetchall()]
            return cols, rows
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to load class attendance summary: {exc}") from exc
        finally:
            conn.close()

    def cancel_reservation(self, reservation_id: int) -> str:
        conn = self.get_connection()
        try:
            with conn:
                cur = conn.execute(self.queries["Q12"], (reservation_id,))
                if cur.rowcount == 0:
                    raise DatabaseError(f"No reservation found with ID {reservation_id}.")
            return f"Reservation {reservation_id} cancelled and removed ({cur.rowcount} row deleted)."
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to cancel reservation: {exc}") from exc
        finally:
            conn.close()

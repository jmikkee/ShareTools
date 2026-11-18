import re
import tkinter as tk
from tkinter import ttk, messagebox
from db import ShareToolsDB, DatabaseError


class ShareToolsGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ShareTools — Community Workshop & Tool Lending Manager")
        self.geometry("980x680+100+100")
        self.db = ShareToolsDB()

        self._build_header()
        self._build_tabs()
        self._build_results_panel()

    def _build_header(self):
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")
        ttk.Label(
            top,
            text="ShareTools Database Management System",
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left")

        ttk.Button(
            top,
            text="Initialize / Reset DB (schema + data)",
            command=self._handle_init_db,
        ).pack(side="right")

    def _build_tabs(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="x", padx=10, pady=5)

        self._build_tab1_tools()
        self._build_tab2_loans()
        self._build_tab3_members()
        self._build_tab4_workbenches()
        self._build_tab5_reports()

    def _build_results_panel(self):
        frame = ttk.LabelFrame(self, text="Query Output & Status", padding=10)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.status_var = tk.StringVar(value="Ready. Select an operation above.")
        ttk.Label(frame, textvariable=self.status_var, foreground="#004085").pack(
            anchor="w", pady=(0, 6)
        )

        tree_wrap = ttk.Frame(frame)
        tree_wrap.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(tree_wrap, show="headings", height=12)
        vsb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        tree_wrap.rowconfigure(0, weight=1)
        tree_wrap.columnconfigure(0, weight=1)

    def _display_table(self, cols: list[str], rows: list[tuple], label: str):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = cols
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=145, anchor="center")

        if not rows:
            self.status_var.set(f"{label}: No matching records found (0 rows returned).")
            messagebox.showinfo("No Results", f"{label}: No matching rows were found.")
            return

        for row in rows:
            self.tree.insert("", "end", values=row)
        self.status_var.set(f"{label}: Returned {len(rows)} row(s).")

    def _parse_positive_int(self, raw: str, field_name: str) -> int:
        val = raw.strip()
        if not val:
            raise ValueError(f"{field_name} is required and cannot be empty.")
        if not val.isdigit() or int(val) <= 0:
            raise ValueError(f"{field_name} must be a positive whole number (got '{val}').")
        return int(val)

    def _require_non_empty(self, raw: str, field_name: str) -> str:
        val = raw.strip()
        if not val:
            raise ValueError(f"{field_name} is required and cannot be empty.")
        return val

    def _validate_date(self, raw: str, field_name: str) -> str:
        val = self._require_non_empty(raw, field_name)
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", val):
            raise ValueError(f"{field_name} must follow YYYY-MM-DD format (got '{val}').")
        return val

    def _validate_month(self, raw: str, field_name: str) -> str:
        val = self._require_non_empty(raw, field_name)
        if not re.match(r"^\d{4}-(0[1-9]|1[0-2])$", val):
            raise ValueError(f"{field_name} must follow YYYY-MM format (got '{val}').")
        return val

    def _handle_init_db(self):
        try:
            msg = self.db.initialize_database()
            self.status_var.set(msg)
            messagebox.showinfo("Database Ready", msg)
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))

    def _build_tab1_tools(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="1. Tools & Maintenance")

        f_search = ttk.LabelFrame(tab, text="Operation 2: Search Tool Catalog", padding=8)
        f_search.pack(fill="x", pady=4)
        ttk.Label(f_search, text="Tool Name or Category Keyword:").grid(row=0, column=0, padx=5)
        self.op2_keyword = ttk.Entry(f_search, width=30)
        self.op2_keyword.grid(row=0, column=1, padx=5)
        ttk.Button(f_search, text="Search Catalog", command=self._run_op2).grid(
            row=0, column=2, padx=8
        )

        f_maint = ttk.LabelFrame(
            tab, text="Operation 6: Flag Tool Copy In Maintenance", padding=8
        )
        f_maint.pack(fill="x", pady=4)
        ttk.Label(f_maint, text="Physical Copy ID:").grid(row=0, column=0, padx=5)
        self.op6_copy_id = ttk.Entry(f_maint, width=15)
        self.op6_copy_id.grid(row=0, column=1, padx=5)
        ttk.Button(f_maint, text="Mark In Maintenance", command=self._run_op6).grid(
            row=0, column=2, padx=8
        )

    def _run_op2(self):
        try:
            kw = self.op2_keyword.get()
            cols, rows = self.db.search_tools(kw)
            self._display_table(cols, rows, f"Operation 2 (Search '{kw.strip() or 'ALL'}')")
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))

    def _run_op6(self):
        try:
            copy_id = self._parse_positive_int(self.op6_copy_id.get(), "Copy ID")
            msg = self.db.flag_tool_maintenance(copy_id)
            self.status_var.set(msg)
            messagebox.showinfo("Updated", msg)
            self._run_op2()
        except ValueError as exc:
            messagebox.showwarning("Invalid Input", str(exc))
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))

    def _build_tab2_loans(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="2. Loans & Overdue")

        f_loan = ttk.LabelFrame(tab, text="Operation 3: Record New Tool Loan", padding=8)
        f_loan.pack(fill="x", pady=4)

        labels = ["Loan ID:", "Copy ID:", "Member ID:", "Staff ID:", "Checkout (YYYY-MM-DD):", "Due Date (YYYY-MM-DD):"]
        self.op3_entries = {}
        for idx, lbl in enumerate(labels):
            r, c = divmod(idx, 3)
            ttk.Label(f_loan, text=lbl).grid(row=r, column=c * 2, sticky="e", padx=4, pady=3)
            ent = ttk.Entry(f_loan, width=16)
            ent.grid(row=r, column=c * 2 + 1, sticky="w", padx=4, pady=3)
            self.op3_entries[lbl] = ent

        ttk.Button(f_loan, text="Create Loan", command=self._run_op3).grid(
            row=2, column=0, columnspan=6, pady=6
        )

        f_over = ttk.LabelFrame(tab, text="Operation 8: Overdue Tools Report (4-Table Join)", padding=8)
        f_over.pack(fill="x", pady=4)
        ttk.Label(f_over, text="As-Of Date (YYYY-MM-DD):").grid(row=0, column=0, padx=5)
        self.op8_date = ttk.Entry(f_over, width=16)
        self.op8_date.insert(0, "2026-11-17")
        self.op8_date.grid(row=0, column=1, padx=5)
        ttk.Button(f_over, text="Run Overdue Report", command=self._run_op8).grid(
            row=0, column=2, padx=8
        )

    def _run_op3(self):
        try:
            loan_id = self._parse_positive_int(self.op3_entries["Loan ID:"].get(), "Loan ID")
            copy_id = self._parse_positive_int(self.op3_entries["Copy ID:"].get(), "Copy ID")
            member_id = self._parse_positive_int(self.op3_entries["Member ID:"].get(), "Member ID")
            staff_id = self._parse_positive_int(self.op3_entries["Staff ID:"].get(), "Staff ID")
            c_date = self._validate_date(
                self.op3_entries["Checkout (YYYY-MM-DD):"].get(), "Checkout Date"
            )
            d_date = self._validate_date(
                self.op3_entries["Due Date (YYYY-MM-DD):"].get(), "Due Date"
            )
            if d_date < c_date:
                raise ValueError("Due Date cannot be earlier than Checkout Date.")

            msg = self.db.create_loan(loan_id, copy_id, member_id, staff_id, c_date, d_date)
            self.status_var.set(msg)
            messagebox.showinfo("Loan Recorded", msg)
        except ValueError as exc:
            messagebox.showwarning("Invalid Input", str(exc))
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))

    def _run_op8(self):
        try:
            as_of = self._validate_date(self.op8_date.get(), "As-Of Date")
            cols, rows = self.db.get_overdue_tools(as_of)
            self._display_table(cols, rows, f"Operation 8 (Overdue as of {as_of})")
        except ValueError as exc:
            messagebox.showwarning("Invalid Input", str(exc))
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))

    def _build_tab3_members(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="3. Members")

        f_reg = ttk.LabelFrame(tab, text="Operation 1: Register New Member", padding=8)
        f_reg.pack(fill="x", pady=4)

        fields = [
            "User ID:", "Username:", "Email:", "Full Name:",
            "Phone:", "Status (Active/Suspended):", "Skills:", "Dues Month (YYYY-MM):"
        ]
        self.op1_entries = {}
        for idx, lbl in enumerate(fields):
            r, c = divmod(idx, 4)
            ttk.Label(f_reg, text=lbl).grid(row=r, column=c * 2, sticky="e", padx=3, pady=3)
            ent = ttk.Entry(f_reg, width=14)
            ent.grid(row=r, column=c * 2 + 1, sticky="w", padx=3, pady=3)
            self.op1_entries[lbl] = ent

        self.op1_entries["Status (Active/Suspended):"].insert(0, "Active")
        self.op1_entries["Dues Month (YYYY-MM):"].insert(0, "2026-11")

        ttk.Button(f_reg, text="Register Member", command=self._run_op1).grid(
            row=2, column=0, columnspan=8, pady=6
        )

        f_prof = ttk.LabelFrame(tab, text="Operation 9: Member Profile Summary (3-Table Join)", padding=8)
        f_prof.pack(fill="x", pady=4)
        ttk.Label(f_prof, text="Member ID:").grid(row=0, column=0, padx=5)
        self.op9_id = ttk.Entry(f_prof, width=15)
        self.op9_id.grid(row=0, column=1, padx=5)
        ttk.Button(f_prof, text="View Profile", command=self._run_op9).grid(
            row=0, column=2, padx=8
        )

    def _run_op1(self):
        try:
            uid = self._parse_positive_int(self.op1_entries["User ID:"].get(), "User ID")
            uname = self._require_non_empty(self.op1_entries["Username:"].get(), "Username")
            email = self._require_non_empty(self.op1_entries["Email:"].get(), "Email")
            if "@" not in email:
                raise ValueError("Email address must contain '@'.")
            fname = self._require_non_empty(self.op1_entries["Full Name:"].get(), "Full Name")
            phone = self._require_non_empty(self.op1_entries["Phone:"].get(), "Phone")
            status = self._require_non_empty(
                self.op1_entries["Status (Active/Suspended):"].get(), "Status"
            )
            if status not in ("Active", "Suspended", "Expired"):
                raise ValueError("Status must be Active, Suspended, or Expired.")
            skills = self.op1_entries["Skills:"].get().strip()
            dmonth = self._validate_month(
                self.op1_entries["Dues Month (YYYY-MM):"].get(), "Dues Month"
            )

            msg = self.db.register_member(uid, uname, email, fname, phone, status, skills, dmonth)
            self.status_var.set(msg)
            messagebox.showinfo("Member Registered", msg)
        except ValueError as exc:
            messagebox.showwarning("Invalid Input", str(exc))
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))

    def _run_op9(self):
        try:
            mid = self._parse_positive_int(self.op9_id.get(), "Member ID")
            cols, rows = self.db.get_member_profile(mid)
            self._display_table(cols, rows, f"Operation 9 (Member Profile {mid})")
        except ValueError as exc:
            messagebox.showwarning("Invalid Input", str(exc))
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))

    def _build_tab4_workbenches(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="4. Workbenches")

        f_res = ttk.LabelFrame(tab, text="Operation 7: Reserve a Workbench Station", padding=8)
        f_res.pack(fill="x", pady=4)

        fields = [
            "Reservation ID:", "Bench ID:", "Member ID:",
            "Date (YYYY-MM-DD):", "Start Hour (8-20):", "End Hour (9-21):"
        ]
        self.op7_entries = {}
        for idx, lbl in enumerate(fields):
            r, c = divmod(idx, 3)
            ttk.Label(f_res, text=lbl).grid(row=r, column=c * 2, sticky="e", padx=4, pady=3)
            ent = ttk.Entry(f_res, width=15)
            ent.grid(row=r, column=c * 2 + 1, sticky="w", padx=4, pady=3)
            self.op7_entries[lbl] = ent

        ttk.Button(f_res, text="Book Workbench", command=self._run_op7).grid(
            row=2, column=0, columnspan=6, pady=6
        )

    def _run_op7(self):
        try:
            rid = self._parse_positive_int(self.op7_entries["Reservation ID:"].get(), "Reservation ID")
            bid = self._parse_positive_int(self.op7_entries["Bench ID:"].get(), "Bench ID")
            mid = self._parse_positive_int(self.op7_entries["Member ID:"].get(), "Member ID")
            rdate = self._validate_date(self.op7_entries["Date (YYYY-MM-DD):"].get(), "Date")
            shour = self._parse_positive_int(self.op7_entries["Start Hour (8-20):"].get(), "Start Hour")
            ehour = self._parse_positive_int(self.op7_entries["End Hour (9-21):"].get(), "End Hour")
            if ehour <= shour:
                raise ValueError("End Hour must be strictly greater than Start Hour.")

            msg = self.db.reserve_workbench(rid, bid, mid, rdate, shour, ehour)
            self.status_var.set(msg)
            messagebox.showinfo("Reservation Confirmed", msg)
        except ValueError as exc:
            messagebox.showwarning("Invalid Input", str(exc))
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))

    def _build_tab5_reports(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text="5. Reports")

        f_fin = ttk.LabelFrame(tab, text="Operation 10: Monthly Financial Summary (GROUP BY)", padding=8)
        f_fin.pack(fill="x", pady=4)
        ttk.Label(f_fin, text="Billing Month (YYYY-MM):").grid(row=0, column=0, padx=5)
        self.op10_month = ttk.Entry(f_fin, width=15)
        self.op10_month.insert(0, "2026-11")
        self.op10_month.grid(row=0, column=1, padx=5)
        ttk.Button(f_fin, text="Run Financial Report", command=self._run_op10).grid(
            row=0, column=2, padx=8
        )

        f_att = ttk.LabelFrame(tab, text="Operation 11: Workshop Class Attendance Summary (GROUP BY)", padding=8)
        f_att.pack(fill="x", pady=4)
        ttk.Button(
            f_att, text="Run Workshop Attendance Report", command=self._run_op11
        ).pack(anchor="w", padx=5, pady=3)

    def _run_op10(self):
        try:
            mstr = self._validate_month(self.op10_month.get(), "Billing Month")
            cols, rows = self.db.get_monthly_financial_report(mstr)
            self._display_table(cols, rows, f"Operation 10 (Financials for {mstr})")
        except ValueError as exc:
            messagebox.showwarning("Invalid Input", str(exc))
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))

    def _run_op11(self):
        try:
            cols, rows = self.db.get_workshop_attendance_report()
            self._display_table(cols, rows, "Operation 11 (Workshop Attendance)")
        except DatabaseError as exc:
            messagebox.showerror("Database Error", str(exc))


if __name__ == "__main__":
    app = ShareToolsGUI()
    app.mainloop()

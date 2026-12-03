import re
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from config import CONFIG
from db import DatabaseError, ShareToolsDB


def parse_positive_int(raw: str, field_name: str) -> int:
    val = raw.strip()
    if not val:
        raise ValueError(f"{field_name} cannot be empty.")
    try:
        num = int(val)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a valid integer (got '{val}').") from exc
    if num <= 0:
        raise ValueError(f"{field_name} must be a positive integer greater than 0.")
    return num


def validate_date_yyyy_mm_dd(raw: str, field_name: str) -> str:
    val = raw.strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", val):
        raise ValueError(f"{field_name} must use YYYY-MM-DD format (e.g., 2026-10-15).")
    try:
        datetime.strptime(val, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(f"{field_name} is not a real calendar date ('{val}').") from exc
    return val


def validate_month_yyyy_mm(raw: str, field_name: str) -> str:
    val = raw.strip()
    if not re.match(r"^\d{4}-(0[1-9]|1[0-2])$", val):
        raise ValueError(f"{field_name} must use YYYY-MM format (e.g., 2026-10).")
    return val


def validate_time_hh_mm(raw: str, field_name: str) -> str:
    val = raw.strip()
    if not re.match(r"^([01]\d|2[0-3]):[0-5]\d$", val):
        raise ValueError(f"{field_name} must use 24-hour HH:MM format (e.g., 18:00).")
    return val


class ShareToolsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(CONFIG["APP_TITLE"])
        self.geometry("1120x740")
        self.minsize(980, 650)

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"))
        self.style.configure("SubHeader.TLabel", font=("Segoe UI", 10, "bold"))
        self.style.configure("Status.TLabel", font=("Segoe UI", 9))

        try:
            self.db = ShareToolsDB()
        except DatabaseError as exc:
            messagebox.showerror("Configuration Error", str(exc))
            raise

        self._build_top_bar()
        self._build_notebook()
        self._build_status_bar()
        self.refresh_all_tables()

    def _build_top_bar(self):
        top = ttk.Frame(self, padding=(12, 8))
        top.pack(fill="x")

        ttk.Label(
            top,
            text="ShareTools — Community Tool Library & Makerspace Manager",
            style="Header.TLabel",
        ).pack(side="left")

        btn_frame = ttk.Frame(top)
        btn_frame.pack(side="right")

        ttk.Button(
            btn_frame,
            text="Refresh All Lists",
            command=self.refresh_all_tables,
        ).pack(side="left", padx=4)

        ttk.Button(
            btn_frame,
            text="Initialize / Reset DB",
            command=self.handle_init_db,
        ).pack(side="left", padx=4)

    def _build_status_bar(self):
        bar = ttk.Frame(self, padding=(12, 6), relief="sunken")
        bar.pack(fill="x", side="bottom")
        self.status_var = tk.StringVar(value=f"Ready | Connected DB: {CONFIG['DB_PATH']}")
        ttk.Label(bar, textvariable=self.status_var, style="Status.TLabel").pack(side="left")

    def set_status(self, message: str, is_error: bool = False):
        prefix = "ERROR: " if is_error else "OK: "
        self.status_var.set(prefix + message)

    def handle_init_db(self):
        if not messagebox.askyesno(
                "Reset Database",
                "This will recreate all tables and reload the default sample data.\nContinue?",
        ):
            return
        try:
            msg = self.db.initialize_database()
            self.set_status(msg)
            self.refresh_all_tables()
            messagebox.showinfo("Database Initialized", msg)
        except DatabaseError as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Initialization Error", str(exc))
    def _create_treeview(self, parent: ttk.Frame) -> ttk.Treeview:
        container = ttk.Frame(parent)
        container.pack(fill="both", expand=True, pady=(6, 0))

        tree = ttk.Treeview(container, show="headings", selectmode="browse")
        vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)
        return tree

    def _populate_tree(self, tree: ttk.Treeview, columns: list[str], rows: list[tuple]):
        tree.delete(*tree.get_children())
        tree["columns"] = columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="w", stretch=True)
        for row in rows:
            tree.insert("", "end", values=row)

    def _build_notebook(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=4)

        self.tab_catalog = ttk.Frame(self.notebook, padding=10)
        self.tab_loans = ttk.Frame(self.notebook, padding=10)
        self.tab_members = ttk.Frame(self.notebook, padding=10)
        self.tab_workbenches = ttk.Frame(self.notebook, padding=10)
        self.tab_reports = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.tab_catalog, text="1. Catalog & Maintenance")
        self.notebook.add(self.tab_loans, text="2. Tool Checkout (Loans)")
        self.notebook.add(self.tab_members, text="3. Members & Classes")
        self.notebook.add(self.tab_workbenches, text="4. Workbench Reservations")
        self.notebook.add(self.tab_reports, text="5. Reports & Financials")

        self._build_catalog_tab()
        self._build_loans_tab()
        self._build_members_tab()
        self._build_workbenches_tab()
        self._build_reports_tab()

    def refresh_all_tables(self):
        try:
            cols, rows = self.db.search_tools("")
            self._populate_tree(self.catalog_tree, cols, rows)

            cols, rows = self.db.list_copies()
            self._populate_tree(self.copies_tree, cols, rows)

            cols, rows = self.db.list_active_loans()
            self._populate_tree(self.loans_tree, cols, rows)

            cols, rows = self.db.list_members()
            self._populate_tree(self.members_tree, cols, rows)

            cols, rows = self.db.list_classes()
            self._populate_tree(self.classes_tree, cols, rows)

            cols, rows = self.db.list_workbenches()
            self._populate_tree(self.benches_tree, cols, rows)

            cols, rows = self.db.list_reservations()
            self._populate_tree(self.reservations_tree, cols, rows)
        except DatabaseError as exc:
            self.set_status(str(exc), is_error=True)

    # =========================================================================
    # TAB 1: Catalog Search (Q2) & Flag Copy for Maintenance (Q6)
    # =========================================================================
    def _build_catalog_tab(self):
        search_frame = ttk.LabelFrame(
            self.tab_catalog, text="Search Tool Catalog by Name or Category (Q2)", padding=8
        )
        search_frame.pack(fill="x")

        ttk.Label(search_frame, text="Keyword:").pack(side="left", padx=(0, 6))
        self.search_kw_var = tk.StringVar()
        entry = ttk.Entry(search_frame, textvariable=self.search_kw_var, width=32)
        entry.pack(side="left", padx=(0, 6))
        entry.bind("<Return>", lambda _e: self.on_search_tools())

        ttk.Button(search_frame, text="Search", command=self.on_search_tools).pack(side="left", padx=4)
        ttk.Button(
            search_frame,
            text="Show All Tools",
            command=lambda: (self.search_kw_var.set(""), self.on_search_tools()),
        ).pack(side="left", padx=4)

        self.catalog_tree = self._create_treeview(self.tab_catalog)

        maint_frame = ttk.LabelFrame(
            self.tab_catalog, text="Physical Copies & Flag for Maintenance (Q6)", padding=8
        )
        maint_frame.pack(fill="both", expand=True, pady=(10, 0))

        ctrl = ttk.Frame(maint_frame)
        ctrl.pack(fill="x")
        ttk.Label(ctrl, text="Copy ID to Flag:").pack(side="left", padx=(0, 6))
        self.maint_copy_id_var = tk.StringVar()
        ttk.Entry(ctrl, textvariable=self.maint_copy_id_var, width=14).pack(side="left", padx=(0, 8))
        ttk.Button(
            ctrl, text="Set Status = In Maintenance", command=self.on_flag_maintenance
        ).pack(side="left")

        self.copies_tree = self._create_treeview(maint_frame)
        self.copies_tree.bind("<<TreeviewSelect>>", self._on_copy_select)

    def _on_copy_select(self, _event):
        sel = self.copies_tree.selection()
        if sel:
            vals = self.copies_tree.item(sel[0], "values")
            if vals:
                self.maint_copy_id_var.set(str(vals[0]))

    def on_search_tools(self):
        kw = self.search_kw_var.get()
        try:
            cols, rows = self.db.search_tools(kw)
            self._populate_tree(self.catalog_tree, cols, rows)
            msg = f"Found {len(rows)} matching tool(s)." if rows else "No tools matched your search."
            self.set_status(msg)
        except DatabaseError as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Search Error", str(exc))

    def on_flag_maintenance(self):
        try:
            copy_id = parse_positive_int(self.maint_copy_id_var.get(), "Copy ID")
            msg = self.db.flag_tool_maintenance(copy_id)
            self.set_status(msg)
            self.refresh_all_tables()
            messagebox.showinfo("Maintenance Updated", msg)
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Maintenance Error", str(exc))
    # =========================================================================
    # TAB 2: Create Tool Loan (Q3, Q3b, Q3c)
    # =========================================================================
    def _build_loans_tab(self):
        form = ttk.LabelFrame(
            self.tab_loans, text="Record New Tool Checkout Loan (Q3 + Q3b Transaction)", padding=10
        )
        form.pack(fill="x")

        fields = [
            ("New Loan ID:", "loan_id_var", "5012"),
            ("Tool Copy ID:", "loan_copy_id_var", "105"),
            ("Borrower Member ID:", "loan_member_id_var", "3"),
            ("Staff ID (Issuer):", "loan_staff_id_var", "1"),
            ("Checkout Date (YYYY-MM-DD):", "loan_checkout_var", "2026-10-15"),
            ("Due Date (YYYY-MM-DD):", "loan_due_var", "2026-10-22"),
        ]

        for idx, (label, attr, default) in enumerate(fields):
            r, c = divmod(idx, 3)
            ttk.Label(form, text=label).grid(row=r, column=c * 2, sticky="e", padx=6, pady=4)
            var = tk.StringVar(value=default)
            setattr(self, attr, var)
            ttk.Entry(form, textvariable=var, width=18).grid(row=r, column=c * 2 + 1, sticky="w", padx=6, pady=4)

        ttk.Button(form, text="Checkout Tool (Create Loan)", command=self.on_create_loan).grid(
            row=2, column=0, columnspan=6, pady=(8, 2)
        )

        list_frame = ttk.LabelFrame(self.tab_loans, text="Currently Active Loans", padding=8)
        list_frame.pack(fill="both", expand=True, pady=(10, 0))
        self.loans_tree = self._create_treeview(list_frame)

    def on_create_loan(self):
        try:
            loan_id = parse_positive_int(self.loan_id_var.get(), "Loan ID")
            copy_id = parse_positive_int(self.loan_copy_id_var.get(), "Tool Copy ID")
            member_id = parse_positive_int(self.loan_member_id_var.get(), "Member ID")
            staff_id = parse_positive_int(self.loan_staff_id_var.get(), "Staff ID")
            checkout_dt = validate_date_yyyy_mm_dd(self.loan_checkout_var.get(), "Checkout Date")
            due_dt = validate_date_yyyy_mm_dd(self.loan_due_var.get(), "Due Date")
            if due_dt < checkout_dt:
                raise ValueError("Due Date must be on or after Checkout Date.")

            msg = self.db.create_loan(loan_id, copy_id, member_id, staff_id, checkout_dt, due_dt)
            self.set_status(msg)
            self.refresh_all_tables()
            messagebox.showinfo("Loan Recorded", msg)
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Checkout Error", str(exc))

    # =========================================================================
    # TAB 3: Register Member (Q1), Schedule Class (Q4), Enroll Member (Q5)
    # =========================================================================
    def _build_members_tab(self):
        top_pane = ttk.Frame(self.tab_members)
        top_pane.pack(fill="x")

        # Left: Register New Member (Q1)
        reg_frame = ttk.LabelFrame(top_pane, text="Register New Member (Q1)", padding=8)
        reg_frame.pack(side="left", fill="both", expand=True, padx=(0, 6))

        reg_fields = [
            ("User ID:", "reg_uid_var", "13"),
            ("Username:", "reg_user_var", "alex_r"),
            ("Email:", "reg_email_var", "alex.r@example.org"),
            ("Full Name:", "reg_name_var", "Alex Rivera"),
            ("Phone:", "reg_phone_var", "318-555-0199"),
            ("Skills:", "reg_skills_var", "Woodworking, Soldering"),
            ("Dues Month (YYYY-MM):", "reg_dues_var", "2026-10"),
        ]
        for idx, (lbl, attr, default) in enumerate(reg_fields):
            ttk.Label(reg_frame, text=lbl).grid(row=idx, column=0, sticky="e", padx=4, pady=2)
            var = tk.StringVar(value=default)
            setattr(self, attr, var)
            ttk.Entry(reg_frame, textvariable=var, width=24).grid(row=idx, column=1, sticky="w", padx=4, pady=2)

        ttk.Label(reg_frame, text="Status:").grid(row=7, column=0, sticky="e", padx=4, pady=2)
        self.reg_status_var = tk.StringVar(value="Active")
        ttk.Combobox(
            reg_frame,
            textvariable=self.reg_status_var,
            values=["Active", "Suspended", "Expired"],
            state="readonly",
            width=21,
        ).grid(row=7, column=1, sticky="w", padx=4, pady=2)

        ttk.Button(reg_frame, text="Register Member", command=self.on_register_member).grid(
            row=8, column=0, columnspan=2, pady=(6, 2)
        )

        # Right: Schedule Class (Q4) & Enroll Member (Q5)
        right_col = ttk.Frame(top_pane)
        right_col.pack(side="left", fill="both", expand=True, padx=(6, 0))

        cls_frame = ttk.LabelFrame(right_col, text="Schedule Workshop Class (Q4)", padding=8)
        cls_frame.pack(fill="x")

        cls_fields = [
            ("Class ID:", "cls_id_var", "207"),
            ("Title:", "cls_title_var", "Intro to CNC Routing"),
            ("Required Skill:", "cls_skill_var", "Woodworking"),
            ("Instructor ID:", "cls_inst_var", "2"),
            ("Date (YYYY-MM-DD):", "cls_date_var", "2026-11-05"),
            ("Start Time (HH:MM):", "cls_time_var", "18:00"),
            ("Max Capacity:", "cls_cap_var", "8"),
        ]
        for idx, (lbl, attr, default) in enumerate(cls_fields):
            ttk.Label(cls_frame, text=lbl).grid(row=idx, column=0, sticky="e", padx=4, pady=2)
            var = tk.StringVar(value=default)
            setattr(self, attr, var)
            ttk.Entry(cls_frame, textvariable=var, width=24).grid(row=idx, column=1, sticky="w", padx=4, pady=2)

        ttk.Button(cls_frame, text="Schedule Class", command=self.on_schedule_class).grid(
            row=7, column=0, columnspan=2, pady=(6, 2)
        )

        enr_frame = ttk.LabelFrame(right_col, text="Enroll Member in Class (Q5)", padding=8)
        enr_frame.pack(fill="x", pady=(8, 0))

        ttk.Label(enr_frame, text="Class ID:").grid(row=0, column=0, padx=4, pady=4)
        self.enr_cls_var = tk.StringVar(value="201")
        ttk.Entry(enr_frame, textvariable=self.enr_cls_var, width=10).grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(enr_frame, text="Member ID:").grid(row=0, column=2, padx=4, pady=4)
        self.enr_mem_var = tk.StringVar(value="6")
        ttk.Entry(enr_frame, textvariable=self.enr_mem_var, width=10).grid(row=0, column=3, padx=4, pady=4)

        ttk.Button(enr_frame, text="Enroll", command=self.on_enroll_member).grid(
            row=0, column=4, padx=6, pady=4
        )

        # Bottom split tables: Members & Classes
        tables_pane = ttk.Frame(self.tab_members)
        tables_pane.pack(fill="both", expand=True, pady=(8, 0))

        m_box = ttk.LabelFrame(tables_pane, text="Registered Users", padding=6)
        m_box.pack(side="left", fill="both", expand=True, padx=(0, 4))
        self.members_tree = self._create_treeview(m_box)

        c_box = ttk.LabelFrame(tables_pane, text="Scheduled Classes", padding=6)
        c_box.pack(side="left", fill="both", expand=True, padx=(4, 0))
        self.classes_tree = self._create_treeview(c_box)

    def on_register_member(self):
        try:
            uid = parse_positive_int(self.reg_uid_var.get(), "User ID")
            username = self.reg_user_var.get().strip()
            email = self.reg_email_var.get().strip()
            full_name = self.reg_name_var.get().strip()
            phone = self.reg_phone_var.get().strip()
            skills = self.reg_skills_var.get().strip()
            dues = validate_month_yyyy_mm(self.reg_dues_var.get(), "Dues Paid Month")
            status = self.reg_status_var.get()

            if not username or not email or not full_name:
                raise ValueError("Username, Email, and Full Name are required.")
            if "@" not in email:
                raise ValueError("Email must contain '@'.")

            msg = self.db.register_member(uid, username, email, full_name, phone, status, skills, dues)
            self.set_status(msg)
            self.refresh_all_tables()
            messagebox.showinfo("Member Registered", msg)
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Registration Error", str(exc))

    def on_schedule_class(self):
        try:
            cid = parse_positive_int(self.cls_id_var.get(), "Class ID")
            title = self.cls_title_var.get().strip()
            skill = self.cls_skill_var.get().strip()
            inst_id = parse_positive_int(self.cls_inst_var.get(), "Instructor ID")
            c_date = validate_date_yyyy_mm_dd(self.cls_date_var.get(), "Class Date")
            s_time = validate_time_hh_mm(self.cls_time_var.get(), "Start Time")
            cap = parse_positive_int(self.cls_cap_var.get(), "Max Capacity")

            if not title:
                raise ValueError("Class Title cannot be empty.")

            msg = self.db.schedule_class(cid, title, skill, inst_id, c_date, s_time, cap)
            self.set_status(msg)
            self.refresh_all_tables()
            messagebox.showinfo("Class Scheduled", msg)
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Schedule Error", str(exc))

    def on_enroll_member(self):
        try:
            cid = parse_positive_int(self.enr_cls_var.get(), "Class ID")
            mid = parse_positive_int(self.enr_mem_var.get(), "Member ID")
            msg = self.db.enroll_member(cid, mid)
            self.set_status(msg)
            self.refresh_all_tables()
            messagebox.showinfo("Enrollment Confirmed", msg)
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Enrollment Error", str(exc))

    # =========================================================================
    # TAB 4: Workbench Reservations (Q7) & Cancel Reservation (Q12)
    # =========================================================================
    def _build_workbenches_tab(self):
        top_controls = ttk.Frame(self.tab_workbenches)
        top_controls.pack(fill="x")

        res_frame = ttk.LabelFrame(
            top_controls, text="Reserve Workbench Time Slot (Q7)", padding=8
        )
        res_frame.pack(side="left", fill="both", expand=True, padx=(0, 6))

        fields = [
            ("Reservation ID:", "res_id_var", "709"),
            ("Bench ID:", "res_bench_var", "1"),
            ("Member ID:", "res_mem_var", "3"),
            ("Date (YYYY-MM-DD):", "res_date_var", "2026-10-18"),
            ("Start Hour (8-20):", "res_start_var", "14"),
            ("End Hour (9-21):", "res_end_var", "16"),
        ]
        for idx, (lbl, attr, default) in enumerate(fields):
            r, c = divmod(idx, 3)
            ttk.Label(res_frame, text=lbl).grid(row=r, column=c * 2, sticky="e", padx=4, pady=4)
            var = tk.StringVar(value=default)
            setattr(self, attr, var)
            ttk.Entry(res_frame, textvariable=var, width=12).grid(row=r, column=c * 2 + 1, sticky="w", padx=4, pady=4)

        ttk.Button(res_frame, text="Confirm Reservation", command=self.on_reserve_bench).grid(
            row=2, column=0, columnspan=6, pady=(6, 2)
        )

        cancel_frame = ttk.LabelFrame(
            top_controls, text="Cancel Reservation (Q12)", padding=8
        )
        cancel_frame.pack(side="left", fill="y", padx=(6, 0))

        ttk.Label(cancel_frame, text="Reservation ID:").pack(pady=(6, 4))
        self.cancel_res_var = tk.StringVar()
        ttk.Entry(cancel_frame, textvariable=self.cancel_res_var, width=14).pack(pady=4)
        ttk.Button(
            cancel_frame, text="Cancel Reservation", command=self.on_cancel_reservation
        ).pack(pady=6)

        tables_pane = ttk.Frame(self.tab_workbenches)
        tables_pane.pack(fill="both", expand=True, pady=(10, 0))

        b_box = ttk.LabelFrame(tables_pane, text="Available Workbenches", padding=6)
        b_box.pack(side="left", fill="both", expand=True, padx=(0, 4))
        self.benches_tree = self._create_treeview(b_box)

        r_box = ttk.LabelFrame(tables_pane, text="Current Reservations (Click row to select)", padding=6)
        r_box.pack(side="left", fill="both", expand=True, padx=(4, 0))
        self.reservations_tree = self._create_treeview(r_box)
        self.reservations_tree.bind("<<TreeviewSelect>>", self._on_res_select)

    def _on_res_select(self, _event):
        sel = self.reservations_tree.selection()
        if sel:
            vals = self.reservations_tree.item(sel[0], "values")
            if vals:
                self.cancel_res_var.set(str(vals[0]))

    def on_reserve_bench(self):
        try:
            rid = parse_positive_int(self.res_id_var.get(), "Reservation ID")
            bid = parse_positive_int(self.res_bench_var.get(), "Bench ID")
            mid = parse_positive_int(self.res_mem_var.get(), "Member ID")
            r_date = validate_date_yyyy_mm_dd(self.res_date_var.get(), "Reservation Date")
            start_h = parse_positive_int(self.res_start_var.get(), "Start Hour")
            end_h = parse_positive_int(self.res_end_var.get(), "End Hour")

            if not (8 <= start_h <= 20 and 9 <= end_h <= 21 and end_h > start_h):
                raise ValueError("Hours must be within 08:00-21:00 and End Hour > Start Hour.")

            msg = self.db.reserve_workbench(rid, bid, mid, r_date, start_h, end_h)
            self.set_status(msg)
            self.refresh_all_tables()
            messagebox.showinfo("Reservation Confirmed", msg)
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Reservation Error", str(exc))

    def on_cancel_reservation(self):
        try:
            rid = parse_positive_int(self.cancel_res_var.get(), "Reservation ID")
            msg = self.db.cancel_reservation(rid)
            self.set_status(msg)
            self.refresh_all_tables()
            messagebox.showinfo("Reservation Cancelled", msg)
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Cancellation Error", str(exc))


    # =========================================================================
    # TAB 5: Reports & Analytics (Q8, Q9, Q10, Q11)
    # =========================================================================
    def _build_reports_tab(self):
        controls = ttk.LabelFrame(
            self.tab_reports, text="Run Administrative & Financial Queries (Q8 - Q11)", padding=8
        )
        controls.pack(fill="x")

        # Q8: Overdue Tools
        ttk.Label(controls, text="As-Of Date (YYYY-MM-DD):").grid(row=0, column=0, padx=4, pady=4, sticky="e")
        self.rep_overdue_var = tk.StringVar(value="2026-10-15")
        ttk.Entry(controls, textvariable=self.rep_overdue_var, width=14).grid(row=0, column=1, padx=4, pady=4)
        ttk.Button(controls, text="Run Overdue Tools (Q8)", command=self.on_run_q8).grid(
            row=0, column=2, padx=6, pady=4, sticky="w"
        )

        # Q9: Member Activity Profile
        ttk.Label(controls, text="Member ID:").grid(row=0, column=3, padx=4, pady=4, sticky="e")
        self.rep_member_var = tk.StringVar(value="3")
        ttk.Entry(controls, textvariable=self.rep_member_var, width=10).grid(row=0, column=4, padx=4, pady=4)
        ttk.Button(controls, text="Run Member Profile (Q9)", command=self.on_run_q9).grid(
            row=0, column=5, padx=6, pady=4, sticky="w"
        )

        # Q10: Monthly Financial Summary
        ttk.Label(controls, text="Billing Month (YYYY-MM):").grid(row=1, column=0, padx=4, pady=4, sticky="e")
        self.rep_month_var = tk.StringVar(value="2026-10")
        ttk.Entry(controls, textvariable=self.rep_month_var, width=14).grid(row=1, column=1, padx=4, pady=4)
        ttk.Button(controls, text="Run Financial Summary (Q10)", command=self.on_run_q10).grid(
            row=1, column=2, padx=6, pady=4, sticky="w"
        )

        # Q11: Workshop Class Attendance
        ttk.Button(
            controls, text="Run Class Attendance Summary (Q11)", command=self.on_run_q11
        ).grid(row=1, column=3, columnspan=3, padx=6, pady=4, sticky="w")

        self.report_title_var = tk.StringVar(value="Report Output (select a report above)")
        ttk.Label(self.tab_reports, textvariable=self.report_title_var, style="SubHeader.TLabel").pack(
            anchor="w", pady=(10, 0)
        )
        self.reports_tree = self._create_treeview(self.tab_reports)

    def on_run_q8(self):
        try:
            dt = validate_date_yyyy_mm_dd(self.rep_overdue_var.get(), "As-Of Date")
            cols, rows = self.db.get_overdue_tools(dt)
            self._populate_tree(self.reports_tree, cols, rows)
            self.report_title_var.set(f"Q8: Overdue Tools as of {dt} ({len(rows)} row(s))")
            self.set_status(f"Overdue report generated ({len(rows)} overdue loans).")
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Report Error", str(exc))

    def on_run_q9(self):
        try:
            mid = parse_positive_int(self.rep_member_var.get(), "Member ID")
            cols, rows = self.db.get_member_profile(mid)
            self._populate_tree(self.reports_tree, cols, rows)
            self.report_title_var.set(f"Q9: Member Activity Profile for ID {mid} ({len(rows)} row(s))")
            self.set_status(f"Loaded profile for Member {mid}.")
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Report Error", str(exc))

    def on_run_q10(self):
        try:
            bm = validate_month_yyyy_mm(self.rep_month_var.get(), "Billing Month")
            cols, rows = self.db.get_financial_summary(bm)
            self._populate_tree(self.reports_tree, cols, rows)
            self.report_title_var.set(f"Q10: Financial Summary for {bm} ({len(rows)} row(s))")
            self.set_status(f"Loaded financial summary for {bm}.")
        except (ValueError, DatabaseError) as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Report Error", str(exc))

    def on_run_q11(self):
        try:
            cols, rows = self.db.get_class_attendance()
            self._populate_tree(self.reports_tree, cols, rows)
            self.report_title_var.set(f"Q11: Workshop Class Attendance & Fill Rate ({len(rows)} row(s))")
            self.set_status("Loaded workshop class attendance summary.")
        except DatabaseError as exc:
            self.set_status(str(exc), is_error=True)
            messagebox.showerror("Report Error", str(exc))


if __name__ == "__main__":
    app = ShareToolsApp()
    app.mainloop()

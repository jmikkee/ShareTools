PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Class_Enrollment;
DROP TABLE IF EXISTS Workshop_Class;
DROP TABLE IF EXISTS Reservation;
DROP TABLE IF EXISTS Workbench;
DROP TABLE IF EXISTS Loan;
DROP TABLE IF EXISTS Tool_Copy;
DROP TABLE IF EXISTS Tool;
DROP TABLE IF EXISTS User_Account;

CREATE TABLE User_Account (
                              user_id INTEGER PRIMARY KEY,
                              username TEXT NOT NULL UNIQUE,
                              email TEXT NOT NULL UNIQUE CHECK (instr(email, '@') > 1),
                              full_name TEXT NOT NULL,
                              phone TEXT,
                              role TEXT NOT NULL CHECK (role IN ('Member', 'Staff', 'Instructor')),
                              account_status TEXT NOT NULL DEFAULT 'Active' CHECK (account_status IN ('Active', 'Suspended', 'Expired')),
                              skills TEXT,
                              dues_paid_month TEXT CHECK (dues_paid_month GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]'),
    fine_balance REAL NOT NULL DEFAULT 0.00 CHECK (fine_balance >= 0)
);

CREATE TABLE Tool (
                      tool_id INTEGER PRIMARY KEY,
                      tool_name TEXT NOT NULL,
                      category TEXT NOT NULL,
                      brand TEXT,
                      replacement_cost REAL NOT NULL CHECK (replacement_cost >= 0)
);

CREATE TABLE Tool_Copy (
                           copy_id INTEGER PRIMARY KEY,
                           tool_id INTEGER NOT NULL,
                           serial_number TEXT NOT NULL UNIQUE,
                           status TEXT NOT NULL DEFAULT 'Available' CHECK (status IN ('Available', 'Checked Out', 'In Maintenance', 'Retired')),
                           condition_notes TEXT,
                           FOREIGN KEY (tool_id) REFERENCES Tool(tool_id) ON DELETE CASCADE
);

CREATE TABLE Loan (
                      loan_id INTEGER PRIMARY KEY,
                      copy_id INTEGER NOT NULL,
                      member_id INTEGER NOT NULL,
                      issued_by_staff_id INTEGER NOT NULL,
                      checkout_date TEXT NOT NULL,
                      due_date TEXT NOT NULL CHECK (due_date >= checkout_date),
                      return_date TEXT,
                      FOREIGN KEY (copy_id) REFERENCES Tool_Copy(copy_id),
                      FOREIGN KEY (member_id) REFERENCES User_Account(user_id),
                      FOREIGN KEY (issued_by_staff_id) REFERENCES User_Account(user_id)
);

CREATE TABLE Workbench (
                           bench_id INTEGER PRIMARY KEY,
                           station_name TEXT NOT NULL UNIQUE,
                           zone TEXT NOT NULL,
                           has_power INTEGER NOT NULL DEFAULT 1 CHECK (has_power IN (0, 1))
);

CREATE TABLE Reservation (
                             reservation_id INTEGER PRIMARY KEY,
                             bench_id INTEGER NOT NULL,
                             member_id INTEGER NOT NULL,
                             res_date TEXT NOT NULL,
                             start_hour INTEGER NOT NULL CHECK (start_hour BETWEEN 8 AND 20),
                             end_hour INTEGER NOT NULL CHECK (end_hour BETWEEN 9 AND 21 AND end_hour > start_hour),
                             FOREIGN KEY (bench_id) REFERENCES Workbench(bench_id) ON DELETE CASCADE,
                             FOREIGN KEY (member_id) REFERENCES User_Account(user_id) ON DELETE CASCADE
);

CREATE TABLE Workshop_Class (
                                class_id INTEGER PRIMARY KEY,
                                title TEXT NOT NULL,
                                required_skill TEXT,
                                instructor_id INTEGER NOT NULL,
                                class_date TEXT NOT NULL,
                                start_time TEXT NOT NULL,
                                max_capacity INTEGER NOT NULL CHECK (max_capacity > 0),
                                status TEXT NOT NULL DEFAULT 'Scheduled' CHECK (status IN ('Scheduled', 'Completed', 'Cancelled')),
                                FOREIGN KEY (instructor_id) REFERENCES User_Account(user_id)
);

CREATE TABLE Class_Enrollment (
                                  class_id INTEGER NOT NULL,
                                  member_id INTEGER NOT NULL,
                                  enrolled_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                  PRIMARY KEY (class_id, member_id),
                                  FOREIGN KEY (class_id) REFERENCES Workshop_Class(class_id) ON DELETE CASCADE,
                                  FOREIGN KEY (member_id) REFERENCES User_Account(user_id) ON DELETE CASCADE
);

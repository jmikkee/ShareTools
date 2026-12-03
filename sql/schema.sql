PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Class_Enrollment;
DROP TABLE IF EXISTS Workshop_Class;
DROP TABLE IF EXISTS Reservation;
DROP TABLE IF EXISTS Workbench;
DROP TABLE IF EXISTS Loan;
DROP TABLE IF EXISTS Tool_Copy;
DROP TABLE IF EXISTS Software;
DROP TABLE IF EXISTS Hardware;
DROP TABLE IF EXISTS Tool;
DROP TABLE IF EXISTS User_Account;

CREATE TABLE User_Account (
                              user_id         INTEGER PRIMARY KEY,
                              username        TEXT NOT NULL UNIQUE,
                              email           TEXT NOT NULL UNIQUE,
                              full_name       TEXT NOT NULL,
                              phone           TEXT NOT NULL,
                              role            TEXT NOT NULL DEFAULT 'Member' CHECK (role IN ('Member', 'Staff', 'Instructor')),
                              account_status  TEXT NOT NULL DEFAULT 'Active' CHECK (account_status IN ('Active', 'Suspended', 'Expired')),
                              skills          TEXT,
                              dues_paid_month TEXT NOT NULL CHECK (length(dues_paid_month) = 7 AND substr(dues_paid_month, 5, 1) = '-'),
                              monthly_dues    REAL NOT NULL DEFAULT 25.00 CHECK (monthly_dues >= 0),
                              fine_balance    REAL NOT NULL DEFAULT 0.00 CHECK (fine_balance >= 0)
);

CREATE TABLE Tool (
                      tool_id         INTEGER PRIMARY KEY,
                      tool_name       TEXT NOT NULL,
                      category        TEXT NOT NULL,
                      tool_type       TEXT NOT NULL CHECK (tool_type IN ('Hardware', 'Software')),
                      daily_late_fee  REAL NOT NULL DEFAULT 2.00 CHECK (daily_late_fee >= 0)
);

CREATE TABLE Hardware (
                          tool_id         INTEGER PRIMARY KEY,
                          power_source    TEXT NOT NULL CHECK (power_source IN ('Corded', 'Battery', 'Manual', 'Gas')),
                          safety_gear_req TEXT NOT NULL,
                          FOREIGN KEY (tool_id) REFERENCES Tool(tool_id) ON DELETE CASCADE
);

CREATE TABLE Software (
                          tool_id         INTEGER PRIMARY KEY,
                          license_vendor  TEXT NOT NULL,
                          os_platform     TEXT NOT NULL,
                          FOREIGN KEY (tool_id) REFERENCES Tool(tool_id) ON DELETE CASCADE
);

CREATE TABLE Tool_Copy (
                           copy_id         INTEGER PRIMARY KEY,
                           tool_id         INTEGER NOT NULL,
                           serial_number   TEXT NOT NULL UNIQUE,
                           condition_notes TEXT,
                           status          TEXT NOT NULL DEFAULT 'Available' CHECK (status IN ('Available', 'Checked Out', 'In Maintenance')),
                           FOREIGN KEY (tool_id) REFERENCES Tool(tool_id) ON DELETE CASCADE
);

CREATE TABLE Loan (
                      loan_id         INTEGER PRIMARY KEY,
                      copy_id         INTEGER NOT NULL,
                      member_id       INTEGER NOT NULL,
                      staff_id        INTEGER NOT NULL,
                      checkout_date   TEXT NOT NULL,
                      due_date        TEXT NOT NULL,
                      return_date     TEXT,
                      CHECK (due_date >= checkout_date),
                      CHECK (return_date IS NULL OR return_date >= checkout_date),
                      FOREIGN KEY (copy_id) REFERENCES Tool_Copy(copy_id),
                      FOREIGN KEY (member_id) REFERENCES User_Account(user_id),
                      FOREIGN KEY (staff_id) REFERENCES User_Account(user_id)
);

CREATE TABLE Workbench (
                           bench_id        INTEGER PRIMARY KEY,
                           station_name    TEXT NOT NULL UNIQUE,
                           zone            TEXT NOT NULL,
                           has_power       INTEGER NOT NULL DEFAULT 1 CHECK (has_power IN (0, 1))
);

CREATE TABLE Reservation (
                             reservation_id  INTEGER PRIMARY KEY,
                             bench_id        INTEGER NOT NULL,
                             member_id       INTEGER NOT NULL,
                             res_date        TEXT NOT NULL,
                             start_hour      INTEGER NOT NULL CHECK (start_hour BETWEEN 8 AND 20),
                             end_hour        INTEGER NOT NULL CHECK (end_hour BETWEEN 9 AND 21 AND end_hour > start_hour),
                             FOREIGN KEY (bench_id) REFERENCES Workbench(bench_id),
                             FOREIGN KEY (member_id) REFERENCES User_Account(user_id)
);

CREATE TABLE Workshop_Class (
                                class_id        INTEGER PRIMARY KEY,
                                title           TEXT NOT NULL,
                                required_skill  TEXT,
                                instructor_id   INTEGER NOT NULL,
                                class_date      TEXT NOT NULL,
                                start_time      TEXT NOT NULL,
                                max_capacity    INTEGER NOT NULL CHECK (max_capacity > 0),
                                status          TEXT NOT NULL DEFAULT 'Completed' CHECK (status IN ('Scheduled', 'Completed', 'Cancelled')),
                                FOREIGN KEY (instructor_id) REFERENCES User_Account(user_id)
);

CREATE TABLE Class_Enrollment (
                                  class_id        INTEGER NOT NULL,
                                  member_id       INTEGER NOT NULL,
                                  attended        INTEGER NOT NULL DEFAULT 1 CHECK (attended IN (0, 1)),
                                  PRIMARY KEY (class_id, member_id),
                                  FOREIGN KEY (class_id) REFERENCES Workshop_Class(class_id) ON DELETE CASCADE,
                                  FOREIGN KEY (member_id) REFERENCES User_Account(user_id) ON DELETE CASCADE
);

-- Extra Credit Index (Section 4): Accelerates active loan count lookups (Q3c) and member loan history joins (Q9)
CREATE INDEX idx_loan_member_return ON Loan(member_id, return_date);

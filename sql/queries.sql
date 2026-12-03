-- Q1: Register a new library member
INSERT INTO User_Account (user_id, username, email, full_name, phone, role, account_status, skills, dues_paid_month)
VALUES (?, ?, ?, ?, ?, 'Member', ?, ?, ?);

-- Q2: Search tool catalog by name or category
SELECT t.tool_id, t.tool_name, t.category, t.brand,
       printf('$%.2f', t.replacement_cost) AS replacement_cost,
       COUNT(tc.copy_id) AS total_copies,
       SUM(CASE WHEN tc.status = 'Available' THEN 1 ELSE 0 END) AS available_copies
FROM Tool t
         LEFT JOIN Tool_Copy tc ON t.tool_id = tc.tool_id
WHERE t.tool_name LIKE ? OR t.category LIKE ?
GROUP BY t.tool_id
ORDER BY t.tool_id;

-- Q3: Record a new tool checkout loan
INSERT INTO Loan (loan_id, copy_id, member_id, issued_by_staff_id, checkout_date, due_date)
VALUES (?, ?, ?, ?, ?, ?);

-- Q3b: Mark checked-out tool copy as Checked Out
UPDATE Tool_Copy
SET status = 'Checked Out'
WHERE copy_id = ?;

-- Q3c: Check active loan count for a member
SELECT COUNT(*) AS active_loans
FROM Loan
WHERE member_id = ? AND return_date IS NULL;

-- Q4: Schedule a new workshop class
INSERT INTO Workshop_Class (class_id, title, required_skill, instructor_id, class_date, start_time, max_capacity, status)
VALUES (?, ?, ?, ?, ?, ?, ?, 'Scheduled');

-- Q5: Enroll a member in a workshop class
INSERT INTO Class_Enrollment (class_id, member_id)
VALUES (?, ?);

-- Q6: Flag a physical tool copy for maintenance
UPDATE Tool_Copy
SET status = 'In Maintenance'
WHERE copy_id = ?;

-- Q7: Reserve a workbench time slot
INSERT INTO Reservation (reservation_id, bench_id, member_id, res_date, start_hour, end_hour)
VALUES (?, ?, ?, ?, ?, ?);

-- Q8: Overdue tools report as of a given date
SELECT l.loan_id, t.tool_name, tc.serial_number, u.full_name AS borrower, u.email,
       l.checkout_date, l.due_date,
       CAST(julianday(?) - julianday(l.due_date) AS INTEGER) AS days_overdue
FROM Loan l
         JOIN Tool_Copy tc ON l.copy_id = tc.copy_id
         JOIN Tool t ON tc.tool_id = t.tool_id
         JOIN User_Account u ON l.member_id = u.user_id
WHERE l.return_date IS NULL AND l.due_date < ?
ORDER BY days_overdue DESC;

-- Q9: Member activity profile (loans, classes, and reservations)
SELECT u.user_id, u.full_name, u.account_status, u.skills,
       printf('$%.2f', u.fine_balance) AS fine_balance,
       (SELECT COUNT(*) FROM Loan l WHERE l.member_id = u.user_id) AS total_loans,
       (SELECT COUNT(*) FROM Class_Enrollment ce WHERE ce.member_id = u.user_id) AS classes_enrolled,
       (SELECT COUNT(*) FROM Reservation r WHERE r.member_id = u.user_id) AS bench_reservations
FROM User_Account u
WHERE u.user_id = ?;

-- Q10: Monthly financial summary (dues and fines)
SELECT ? AS billing_month,
       COUNT(CASE WHEN dues_paid_month = ? THEN 1 END) AS paid_members,
       printf('$%.2f', COUNT(CASE WHEN dues_paid_month = ? THEN 1 END) * 25.00) AS dues_collected,
       printf('$%.2f', COALESCE(SUM(fine_balance), 0)) AS outstanding_fines
FROM User_Account
WHERE role = 'Member';

-- Q11: Workshop class attendance and fill rate
SELECT wc.class_id, wc.title, u.full_name AS instructor, wc.class_date, wc.status,
       COUNT(ce.member_id) AS enrolled_count,
       wc.max_capacity,
       printf('%.0f%%', (COUNT(ce.member_id) * 100.0) / wc.max_capacity) AS fill_rate
FROM Workshop_Class wc
         JOIN User_Account u ON wc.instructor_id = u.user_id
         LEFT JOIN Class_Enrollment ce ON wc.class_id = ce.class_id
GROUP BY wc.class_id
ORDER BY wc.class_id;

-- Q12: Cancel and delete a workbench reservation
DELETE FROM Reservation
WHERE reservation_id = ?;

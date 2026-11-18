-- Q1: Register a new member
INSERT INTO User_Account (user_id, username, email, full_name, phone, role, account_status, skills, dues_paid_month, monthly_dues, fine_balance)
VALUES (?, ?, ?, ?, ?, 'Member', ?, ?, ?, 25.00, 0.00);

-- Q2: Search tool catalog and count total vs. available physical copies
SELECT t.tool_id,
       t.tool_name,
       t.category,
       t.tool_type,
       COUNT(tc.copy_id) AS total_copies,
       SUM(CASE WHEN tc.status = 'Available' THEN 1 ELSE 0 END) AS available_copies
FROM Tool t
         LEFT JOIN Tool_Copy tc ON t.tool_id = tc.tool_id
WHERE t.tool_name LIKE ? OR t.category LIKE ?
GROUP BY t.tool_id, t.tool_name, t.category, t.tool_type
ORDER BY t.tool_name;

-- Q3: Create a new tool loan
INSERT INTO Loan (loan_id, copy_id, member_id, staff_id, checkout_date, due_date, return_date)
VALUES (?, ?, ?, ?, ?, ?, NULL);

-- Q3b: Update Tool_Copy status to Checked Out
UPDATE Tool_Copy
SET status = 'Checked Out'
WHERE copy_id = ? AND status = 'Available';

-- Q3c: Check active loan count for a member (business rule: max 5 loans)
SELECT COUNT(*) AS active_loans
FROM Loan
WHERE member_id = ? AND return_date IS NULL;

-- Q4: Schedule a new DIY workshop class (Planned for PM4)
INSERT INTO Workshop_Class (class_id, title, required_skill, instructor_id, class_date, start_time, max_capacity, status)
VALUES (?, ?, ?, ?, ?, ?, ?, 'Scheduled');

-- Q5: Enroll a member into a workshop class (Planned for PM4)
INSERT INTO Class_Enrollment (class_id, member_id, attended)
VALUES (?, ?, 0);

-- Q6: Flag a damaged tool copy as In Maintenance
UPDATE Tool_Copy
SET status = 'In Maintenance'
WHERE copy_id = ?;

-- Q7: Book a workbench reservation
INSERT INTO Reservation (reservation_id, bench_id, member_id, res_date, start_hour, end_hour)
VALUES (?, ?, ?, ?, ?, ?);

-- Q8: Overdue tool copies report (4-table join)
SELECT l.loan_id,
       t.tool_name,
       tc.serial_number,
       u.full_name AS borrower_name,
       u.phone AS borrower_phone,
       l.due_date
FROM Loan l
         JOIN Tool_Copy tc ON l.copy_id = tc.copy_id
         JOIN Tool t ON tc.tool_id = t.tool_id
         JOIN User_Account u ON l.member_id = u.user_id
WHERE l.return_date IS NULL AND l.due_date < ?
ORDER BY l.due_date ASC;

-- Q9: Consolidated member profile (3-table join)
SELECT u.user_id,
       u.full_name,
       u.account_status,
       u.fine_balance,
       COUNT(DISTINCT l.loan_id) AS total_loans,
       COUNT(DISTINCT r.reservation_id) AS total_reservations
FROM User_Account u
         LEFT JOIN Loan l ON u.user_id = l.member_id
         LEFT JOIN Reservation r ON u.user_id = r.member_id
WHERE u.user_id = ?
GROUP BY u.user_id, u.full_name, u.account_status, u.fine_balance;

-- Q10: Monthly financial summary report of dues and fines
SELECT dues_paid_month AS billing_month,
       COUNT(user_id) AS member_count,
       ROUND(SUM(monthly_dues), 2) AS total_dues_collected,
       ROUND(SUM(fine_balance), 2) AS total_outstanding_fines
FROM User_Account
WHERE dues_paid_month = ?
GROUP BY dues_paid_month;

-- Q11: Workshop class attendance summary
SELECT wc.class_id,
       wc.title,
       wc.class_date,
       wc.max_capacity,
       SUM(CASE WHEN ce.attended = 1 THEN 1 ELSE 0 END) AS attendees_present,
       ROUND(100.0 * SUM(CASE WHEN ce.attended = 1 THEN 1 ELSE 0 END) / wc.max_capacity, 1) AS fill_rate_pct
FROM Workshop_Class wc
         LEFT JOIN Class_Enrollment ce ON wc.class_id = ce.class_id
WHERE wc.status = 'Completed'
GROUP BY wc.class_id, wc.title, wc.class_date, wc.max_capacity
ORDER BY wc.class_date DESC;

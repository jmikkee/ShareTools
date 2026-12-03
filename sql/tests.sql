-- Verification & Constraint Tests for ShareTools
PRAGMA foreign_keys = ON;

-- 1. Verify initial table row counts
SELECT 'User_Account' AS table_name, COUNT(*) AS row_count FROM User_Account
UNION ALL SELECT 'Tool', COUNT(*) FROM Tool
UNION ALL SELECT 'Tool_Copy', COUNT(*) FROM Tool_Copy
UNION ALL SELECT 'Loan', COUNT(*) FROM Loan
UNION ALL SELECT 'Workbench', COUNT(*) FROM Workbench
UNION ALL SELECT 'Reservation', COUNT(*) FROM Reservation
UNION ALL SELECT 'Workshop_Class', COUNT(*) FROM Workshop_Class
UNION ALL SELECT 'Class_Enrollment', COUNT(*) FROM Class_Enrollment;

-- 2. Verify Q2 Catalog Search
SELECT t.tool_id, t.tool_name, COUNT(tc.copy_id) AS copies
FROM Tool t LEFT JOIN Tool_Copy tc ON t.tool_id = tc.tool_id
GROUP BY t.tool_id;

-- 3. Verify Q11 Class Attendance Fill Rates
SELECT wc.class_id, wc.title, COUNT(ce.member_id) AS enrolled, wc.max_capacity
FROM Workshop_Class wc LEFT JOIN Class_Enrollment ce ON wc.class_id = ce.class_id
GROUP BY wc.class_id;

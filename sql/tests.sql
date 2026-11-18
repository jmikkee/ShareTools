PRAGMA foreign_keys = ON;

SELECT 'User_Account' AS table_name, COUNT(*) AS row_count FROM User_Account
UNION ALL SELECT 'Tool', COUNT(*) FROM Tool
UNION ALL SELECT 'Tool_Copy', COUNT(*) FROM Tool_Copy
UNION ALL SELECT 'Loan', COUNT(*) FROM Loan
UNION ALL SELECT 'Workbench', COUNT(*) FROM Workbench
UNION ALL SELECT 'Reservation', COUNT(*) FROM Reservation
UNION ALL SELECT 'Workshop_Class', COUNT(*) FROM Workshop_Class
UNION ALL SELECT 'Class_Enrollment', COUNT(*) FROM Class_Enrollment;

PRAGMA foreign_keys = ON;

INSERT INTO User_Account (user_id, username, email, full_name, phone, role, account_status, skills, dues_paid_month, monthly_dues, fine_balance) VALUES
                                                                                                                                                     (101, 'jcalhoun', 'jon@sharetools.org', 'Jon Calhoun', '318-555-0101', 'Staff', 'Active', 'Woodworking, CAD', '2026-11', 25.00, 0.00),
                                                                                                                                                     (102, 'mrodriguez', 'maria@example.com', 'Maria Rodriguez', '318-555-0102', 'Member', 'Active', 'Soldering, Lathe', '2026-11', 25.00, 4.00),
                                                                                                                                                     (103, 'dchen', 'david@example.com', 'David Chen', '318-555-0103', 'Member', 'Active', '3D Printing', '2026-11', 25.00, 12.00),
                                                                                                                                                     (104, 'swilliams', 'sarah@example.com', 'Sarah Williams', '318-555-0104', 'Instructor', 'Active', 'Welding, Woodworking', '2026-11', 25.00, 0.00),
                                                                                                                                                     (105, 'tbrooks', 'tyler@example.com', 'Tyler Brooks', '318-555-0105', 'Member', 'Suspended', 'Basic Hand Tools', '2026-10', 25.00, 30.00);

INSERT INTO Tool (tool_id, tool_name, category, tool_type, daily_late_fee) VALUES
                                                                               (201, 'DeWalt 20V Cordless Drill', 'Power Tools', 'Hardware', 3.00),
                                                                               (202, 'Bosch Orbital Sander', 'Woodworking', 'Hardware', 2.50),
                                                                               (203, 'Honda Push Lawnmower', 'Lawn & Garden', 'Hardware', 5.00),
                                                                               (204, 'AutoCAD Workshop Seat', 'Design Software', 'Software', 1.50);

INSERT INTO Hardware (tool_id, power_source, safety_gear_req) VALUES
                                                                  (201, 'Battery', 'Safety Glasses'),
                                                                  (202, 'Corded', 'Dust Mask, Safety Glasses'),
                                                                  (203, 'Gas', 'Ear Protection, Closed-Toe Shoes');

INSERT INTO Software (tool_id, license_vendor, os_platform) VALUES
    (204, 'Autodesk', 'Windows 11 / macOS');

INSERT INTO Tool_Copy (copy_id, tool_id, serial_number, condition_notes, status) VALUES
                                                                                     (301, 201, 'DW-9901', 'Good condition, includes 2 batteries', 'Available'),
                                                                                     (302, 201, 'DW-9902', 'Checked out to member', 'Checked Out'),
                                                                                     (303, 202, 'BS-4410', 'New sanding pad installed', 'Available'),
                                                                                     (304, 203, 'HN-7721', 'Blade sharpened recently', 'Available'),
                                                                                     (305, 204, 'AC-1001', 'Workstation #2 license', 'Available');

INSERT INTO Loan (loan_id, copy_id, member_id, staff_id, checkout_date, due_date, return_date) VALUES
                                                                                                   (1001, 302, 102, 101, '2026-11-01', '2026-11-08', NULL),
                                                                                                   (1002, 303, 103, 101, '2026-10-15', '2026-10-22', '2026-10-21');

INSERT INTO Workbench (bench_id, station_name, zone, has_power) VALUES
                                                                    (1, 'Woodshop Bench A', 'North Bay', 1),
                                                                    (2, 'Electronics Station B', 'East Lab', 1),
                                                                    (3, 'Assembly Table C', 'Main Floor', 0);

INSERT INTO Reservation (reservation_id, bench_id, member_id, res_date, start_hour, end_hour) VALUES
                                                                                                  (501, 1, 102, '2026-11-20', 10, 12),
                                                                                                  (502, 2, 103, '2026-11-20', 14, 17);

INSERT INTO Workshop_Class (class_id, title, required_skill, instructor_id, class_date, start_time, max_capacity, status) VALUES
                                                                                                                              (401, 'Intro to Safe Woodturning', 'None', 104, '2026-10-12', '18:00', 10, 'Completed'),
                                                                                                                              (402, 'Soldering & Circuit Repair', 'None', 104, '2026-11-05', '17:30', 8, 'Completed');

INSERT INTO Class_Enrollment (class_id, member_id, attended) VALUES
                                                                 (401, 102, 1),
                                                                 (401, 103, 1),
                                                                 (401, 105, 0),
                                                                 (402, 102, 1),
                                                                 (402, 103, 1);

PRAGMA foreign_keys = ON;

INSERT INTO User_Account (user_id, username, email, full_name, phone, role, account_status, skills, dues_paid_month, fine_balance) VALUES
                                                                                                                                       (1, 'sarah_staff', 'sarah@sharetools.org', 'Sarah Jenkins', '318-555-0101', 'Staff', 'Active', 'Inventory, Safety', '2026-10', 0.00),
                                                                                                                                       (2, 'marcus_inst', 'marcus@sharetools.org', 'Marcus Vance', '318-555-0102', 'Instructor', 'Active', 'Woodworking, CNC, Welding', '2026-10', 0.00),
                                                                                                                                       (3, 'devon_m', 'devon@example.com', 'Devon Brooks', '318-555-0103', 'Member', 'Active', 'Woodworking', '2026-10', 0.00),
                                                                                                                                       (4, 'elena_g', 'elena@example.com', 'Elena Gomez', '318-555-0104', 'Member', 'Active', 'Soldering, Electronics', '2026-10', 5.00),
                                                                                                                                       (5, 'tyler_w', 'tyler@example.com', 'Tyler Washington', '318-555-0105', 'Member', 'Suspended', 'Auto Repair', '2026-08', 25.00),
                                                                                                                                       (6, 'priya_p', 'priya@example.com', 'Priya Patel', '318-555-0106', 'Member', 'Active', 'Woodworking, Sewing', '2026-10', 0.00);

INSERT INTO Tool (tool_id, tool_name, category, brand, replacement_cost) VALUES
                                                                             (10, 'Cordless Hammer Drill 20V', 'Power Tools', 'DeWalt', 149.99),
                                                                             (11, '10-Inch Sliding Miter Saw', 'Woodworking', 'Makita', 389.00),
                                                                             (12, 'Digital Soldering Station', 'Electronics', 'Hakko', 115.50),
                                                                             (13, 'Orbital Random Sander', 'Woodworking', 'Bosch', 89.00),
                                                                             (14, 'Hydraulic Floor Jack 3-Ton', 'Automotive', 'Dayton', 179.00);

INSERT INTO Tool_Copy (copy_id, tool_id, serial_number, status, condition_notes) VALUES
                                                                                     (101, 10, 'DW-20V-001', 'Checked Out', 'Includes two 5Ah batteries'),
                                                                                     (102, 10, 'DW-20V-002', 'Available', 'Good condition'),
                                                                                     (103, 11, 'MK-MS-001', 'Checked Out', '80-tooth finish blade installed'),
                                                                                     (104, 12, 'HK-SD-001', 'Available', 'Extra chisel tips in case'),
                                                                                     (105, 13, 'BS-OS-001', 'Available', 'Includes dust bag'),
                                                                                     (106, 14, 'DT-FJ-001', 'In Maintenance', 'Needs hydraulic fluid top-off');

INSERT INTO Loan (loan_id, copy_id, member_id, issued_by_staff_id, checkout_date, due_date, return_date) VALUES
                                                                                                             (5001, 101, 3, 1, '2026-10-01', '2026-10-08', NULL),
                                                                                                             (5002, 103, 4, 1, '2026-10-05', '2026-10-12', NULL),
                                                                                                             (5003, 104, 6, 1, '2026-09-15', '2026-09-22', '2026-09-21');

INSERT INTO Workbench (bench_id, station_name, zone, has_power) VALUES
                                                                    (1, 'Heavy Oak Bench A', 'Woodshop', 1),
                                                                    (2, 'Electronics ESD Station 1', 'Maker Lab', 1),
                                                                    (3, 'Assembly Table B', 'General Floor', 0);

INSERT INTO Reservation (reservation_id, bench_id, member_id, res_date, start_hour, end_hour) VALUES
                                                                                                  (701, 1, 3, '2026-10-18', 9, 12),
                                                                                                  (702, 2, 4, '2026-10-18', 13, 16);

INSERT INTO Workshop_Class (class_id, title, required_skill, instructor_id, class_date, start_time, max_capacity, status) VALUES
                                                                                                                              (201, 'Woodshop Safety & Miter Saw Basics', 'None', 2, '2026-10-20', '18:00', 8, 'Scheduled'),
                                                                                                                              (202, 'Through-Hole Soldering for Beginners', 'None', 2, '2026-10-25', '17:30', 6, 'Scheduled');

INSERT INTO Class_Enrollment (class_id, member_id) VALUES
                                                       (201, 3),
                                                       (201, 4),
                                                       (202, 6);

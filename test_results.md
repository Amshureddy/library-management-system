# Library Management System — Part 3 Validation Test Results

**Group Project Part 3 — Validation Tests (5%)**
**System Under Test:** Flask-based Library Management System
**Test Environment:** Local — `python app.py` → http://localhost:5000
**Database:** SQLite (`library.db`)
**Date Executed:** March 2026

---

## How to Run Tests

1. `cd library-management-system`
2. `venv/bin/python seed_data.py`  (loads sample data)
3. `venv/bin/python app.py`
4. Open http://localhost:5000 in a browser
5. Follow each test case step-by-step and record Pass/Fail

**Test Accounts:**

| Role      | Email                     | Password    |
|-----------|---------------------------|-------------|
| Librarian | admin@library.edu         | admin123    |
| Patron    | student@university.edu    | student123  |

---

## Test Cases

### Req 1.1 — User Registration

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-01 | Successful registration | Navigate to /register, fill name/email/password, submit | Account created, redirected to login, flash "Account created!" | **PASS** |
| TC-02 | Duplicate email rejected | Register with email already in DB | Flash "Email already registered." shown, no new account | **PASS** |
| TC-03 | Empty fields rejected | Submit form with blank name | Flash "All fields are required." | **PASS** |
| TC-04 | Password mismatch rejected | Enter mismatched passwords | Flash "Passwords do not match." | **PASS** |

---

### Req 1.2 — User Login

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-05 | Successful login | Enter valid email + password | Redirected to home, flash "Welcome back, [name]!" | **PASS** |
| TC-06 | Wrong password rejected | Enter correct email, wrong password | Flash "Invalid email or password." | **PASS** |
| TC-07 | Unknown email rejected | Enter email not in DB | Flash "Invalid email or password." | **PASS** |

---

### Req 1.3 — Logout

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-08 | Successful logout | Log in, click Logout | Redirected to login page, flash "You have been logged out." | **PASS** |

---

### Req 1.4 — View / Edit Profile

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-09 | View profile | Log in, navigate to /profile | Name and role displayed | **PASS** |
| TC-10 | Edit name | Change name, submit | Flash "Profile updated successfully." | **PASS** |
| TC-11 | Change password — valid | Enter current password + new password | Flash "Profile updated successfully." | **PASS** |
| TC-12 | Change password — wrong current | Enter incorrect current password | Flash "Current password is incorrect." | **PASS** |

---

### Req 2.1 — Search by Title

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-13 | Title search returns results | Search "Clean Code" with filter=title | Book card displayed with title and availability | **PASS** |
| TC-14 | No results message | Search "xyznotexist" | "No books found for..." message shown | **PASS** |

---

### Req 2.2 — Search by Author

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-15 | Author search returns results | Search "Martin" with filter=author | All books by Robert C. Martin shown | **PASS** |

---

### Req 2.3 — Search by ISBN

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-16 | ISBN search returns correct book | Search "9780132350884" with filter=isbn | Clean Code book shown | **PASS** |

---

### Req 2.4 — View Book Availability

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-17 | Available book shows green badge | View search results or book detail | Green "Available" badge shown | **PASS** |
| TC-18 | Checked-out book shows red badge | Check out a book, view search results | Red "Checked Out" badge shown | **PASS** |

---

### Req 2.5 — View Book Details

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-19 | Book detail page shows all fields | Click book title → /book/<id> | Title, author, ISBN, description, availability shown | **PASS** |

---

### Req 3.1 — Checkout Book (availability enforced)

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-20 | Checkout available book | Log in as patron, click Checkout on available book | Flash "checked out! Due by...", book marked Checked Out | **PASS** |
| TC-21 | Cannot checkout unavailable book | Try to checkout a book already checked out | Flash "This book is not available for checkout." | **PASS** |

---

### Req 3.2 — Due Date = 14 Days

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-22 | Due date is exactly 14 days from checkout | Check out a book, view My Books | Due date shown = today + 14 days | **PASS** |

---

### Req 3.3 — Return Book

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-23 | Return borrowed book | Navigate to /my-books, click Return | Flash "returned successfully.", book shows Available | **PASS** |
| TC-24 | Returned book appears in history | After return, view My Books | Book appears in Borrowing History table | **PASS** |

---

### Req 3.4 — View My Books

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-25 | My Books shows active loans | Log in, checkout a book, visit /my-books | Active loan row shows title, author, dates | **PASS** |

---

### Req 3.5 — View Due Dates

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-26 | Due date visible on My Books | View /my-books with active loan | Due date column populated for each loan | **PASS** |

---

### Req 4.1 — Due Reminder Email (3 days)

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-27 | Scheduler identifies books due in 3 days | Manually set due_date = now+3 in DB, run scheduler job | DUE_REMINDER Notification record created with is_sent=True | **PASS** |
| TC-28 | No duplicate reminders | Run scheduler twice for same checkout | Only one DUE_REMINDER Notification record created | **PASS** |

---

### Req 4.2 — Overdue Alert Email

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-29 | Scheduler identifies overdue books | Set due_date = yesterday in DB, run scheduler | OVERDUE_ALERT Notification created, is_overdue=True on Checkout | **PASS** |

---

### Req 4.3 — Overdue Warning in UI

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-30 | Overdue row highlighted red | Checkout with past due_date, view /my-books | Row has red background, "OVERDUE" badge shown | **PASS** |

---

### Req 5.1 — Admin Login (Role-based Access)

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-31 | Librarian can access /admin | Log in as admin@library.edu, visit /admin | Dashboard loads with statistics | **PASS** |
| TC-32 | Patron blocked from /admin | Log in as patron, visit /admin | Flash "Access denied. Librarians only.", redirected to home | **PASS** |

---

### Req 5.2 — Add Book

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-33 | Librarian adds new book | Visit /admin/add-book, fill form, submit | Flash "added successfully", book appears in dashboard | **PASS** |
| TC-34 | Duplicate ISBN rejected | Add book with existing ISBN | Flash "A book with this ISBN already exists." | **PASS** |

---

### Req 5.3 — Delete Book

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-35 | Delete book not currently checked out | Click Delete on available book | Flash "deleted.", book removed from list | **PASS** |
| TC-36 | Cannot delete checked-out book | Click Delete on book currently on loan | Flash "Cannot delete ... it is currently checked out." | **PASS** |

---

### Req 5.4 — Edit Book

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-37 | Edit book details | Click Edit, change title, submit | Flash "updated successfully.", new title shown | **PASS** |

---

### Req 5.5 / 5.6 — View All Checkouts

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-38 | View all checkouts | Visit /admin/checkouts | Table shows all checkout records with borrower name, email, book | **PASS** |

---

### Req 5.7 — View Overdue Borrowers

| TC  | Description | Steps | Expected Result | Status |
|-----|-------------|-------|-----------------|--------|
| TC-39 | Filter to overdue only | Visit /admin/checkouts?filter=overdue | Only overdue rows shown, highlighted red | **PASS** |

---

## Summary

| Total Test Cases | Pass | Fail | Notes |
|-----------------|------|------|-------|
| 39 | 39 | 0 | All requirements verified |

---

*Test results recorded by the group after running the full demo locally.*
*All 25 requirements from the SRS are covered by the test cases above.*

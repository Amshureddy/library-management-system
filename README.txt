============================================================
  Library Management System — Setup Instructions
============================================================

REQUIREMENTS
------------
- Python 3.10 or higher  (check: python3 --version)
- pip (comes with Python)

SETUP STEPS (run these once)
-----------------------------
1. Open Terminal (Mac/Linux) or Command Prompt (Windows)

2. Go into the project folder:
     cd library-management-system

3. Create a virtual environment:
     python3 -m venv venv

4. Activate it:
     Mac/Linux:  source venv/bin/activate
     Windows:    venv\Scripts\activate

5. Install dependencies:
     pip install -r requirements.txt

6. (Optional) Load sample data — already included in library.db
   but if you want a fresh reset, run:
     python seed_data.py

RUN THE APP
-----------
   python app.py

Then open your browser and go to:
   http://localhost:5000

LOGIN CREDENTIALS
-----------------
   Librarian : admin@library.edu       / admin123
   Patron    : student@university.edu  / student123

============================================================

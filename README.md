# College Course Registration System — MySQL edition

This project uses **MySQL only** for its live database. The Flask website lets students register for and drop courses, shows seat counts, reuses student records by email, and blocks duplicate or full-course registrations. The old `college_registration.db` SQLite file is no longer used by the app.

## What you need

- Python 3.10 or newer and Visual Studio Code with Microsoft's Python extension
- MySQL Server running on your computer
- MySQL Workbench (recommended for importing the schema)

## 1. Create the database

Open `schema.sql` in MySQL Workbench and click the lightning bolt to run all statements. It creates the `college_registration` database and its three tables: `students`, `courses`, and `registrations`.

Alternatively, from a terminal where the MySQL command is available, run:

```bash
mysql -u root -p < schema.sql
```

Enter your MySQL password when prompted. The schema uses InnoDB foreign keys and a unique `(student_id, course_id)` constraint.

## 2. Set up and run from VS Code

Open this folder in VS Code (`File → Open Folder…`), then open `Terminal → New Terminal`.

Create a virtual environment and install packages:

**Windows PowerShell**
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell prevents activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate. If `py` is unavailable, use `python` instead.

**macOS/Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Set the MySQL login details in the terminal before starting. Replace `YOUR_MYSQL_PASSWORD` with the password you chose when installing MySQL:

**Windows PowerShell**
```powershell
$env:DB_USER = "root"
$env:DB_PASSWORD = "YOUR_MYSQL_PASSWORD"
python app.py
```

**macOS/Linux**
```bash
export DB_USER=root
export DB_PASSWORD='YOUR_MYSQL_PASSWORD'
python app.py
```

Optional settings are `DB_HOST` (defaults to `127.0.0.1`), `DB_PORT` (defaults to `3306`), `DB_NAME` (defaults to `college_registration`), and `FLASK_SECRET_KEY`. Set environment variables in the same terminal session where you run the app. Do not commit real passwords to source control.

The app creates any missing tables and inserts three sample courses when it starts. The Database Systems (DB201) course lists **Rupali Sirshath** as its instructor. Visit `http://127.0.0.1:5000` in your browser; leave the terminal running while using it. Press `Ctrl+C` to stop.

The `college_registration.db` file from the earlier SQLite version is kept as an unused backup. Its contents are not automatically copied to MySQL; if you have registrations you need to keep, export them before switching.

## Tables and relationships

- `students`: one row per student; email is unique.
- `courses`: course code, title, instructor, credits, and seat capacity.
- `registrations`: join table between students and courses, with registration time.

One student can register for many courses and each course can have many students. Foreign keys keep registrations connected to valid records; the unique pair stops duplicate enrollment.

This uses Flask's local development server and is intended for learning, not production deployment.

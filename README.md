# Darshan-s-Trekking-management-app
This is my MAD1 Project for IITM BS Degree in Data Science and Applications - Diploma Level project

# TrekMate — Trekking Management Application

A Flask web application that lets an Admin manage treks and trek staff, Trek Staff
run their assigned treks, and Users (Trekkers) discover, book, and track treks —
built for the IITM BS App Development I (MAD-I) course project, May 2026 term.

## Tech Stack

| Layer          | Technology                          |
|----------------|--------------------------------------|
| Backend        | Flask (Python)                       |
| Templating     | Jinja2                               |
| Frontend       | HTML5, Bootstrap 5 (CSS only + its own JS bundle for navbar/alerts) |
| Database       | SQLite                               |
| ORM            | Flask-SQLAlchemy                     |
| Auth           | Flask sessions + Werkzeug password hashing (no third-party auth library) |

JavaScript is used **only** for Bootstrap's own UI widgets (collapsible navbar,
dismissible alerts). Every core requirement — auth, booking, slot management,
role checks, database writes — is plain Flask routes + SQLAlchemy, with zero
custom JavaScript, per the project's mandatory framework rules.

## Features

### Admin
- Dashboard: total treks, users, staff, bookings, pending staff approvals
- Create / edit / delete treks
- Approve or blacklist trek staff registrations
- Assign staff to treks
- Search treks / staff / users by name or email
- Blacklist / reactivate users and staff
- View and filter every booking in the system (full trekking history)

### Trek Staff
- Register (needs Admin approval before first login)
- Dashboard of only their assigned treks, with live registered-trekker counts
- Update trek status (Open / Closed / Ongoing / Completed) and available slots
- View the participant list for each of their treks
- Cannot see or modify treks assigned to other staff (enforced server-side)

### User (Trekker)
- Register and log in immediately (no approval needed)
- Browse only `Open` treks; search by name, filter by difficulty/location
- Book a trek, or automatically join a waitlist if it's full
- View and filter personal booking history; cancel active bookings
- Edit profile / change password

### Unique feature — Auto-Waitlist with Silent Promotion
Most trekking/booking apps (AllTrails, Meetup, Thrillophilia) simply reject a
booking once a listing is full. Here, a full trek instead queues the user as
`Waitlisted`. The moment someone with a confirmed `Booked` slot cancels, the
earliest waitlisted user for that trek is automatically promoted to `Booked` —
no admin or staff action needed — and is notified with a one-time banner the
next time they open their dashboard. This is pure backend logic (SQLAlchemy +
Flask sessions), and it strengthens the "no overbooking" requirement instead
of working around it: nobody is ever placed into a slot that doesn't exist,
and nobody who wanted in is turned away permanently.

## Database Schema

Four tables (see `models.py`):

| Table            | Purpose                                              |
|-------------------|-------------------------------------------------------|
| `users`           | Admin / Trek Staff / Trekker — one table, `role` column |
| `staff_profiles`  | One-to-one extension of `users`, staff-only fields    |
| `treks`           | Trek details, capacity, status, assigned staff        |
| `bookings`        | One row per user-trek booking attempt, with status    |

**Relationships**
- `User` 1—0/1 `StaffProfile` (only rows where `role='staff'` have one)
- `StaffProfile` 1—N `Trek` (a staff member is assigned many treks)
- `User` 1—N `Booking` (a user's full booking history)
- `Trek` 1—N `Booking` (bookings against one trek, capped by `available_slots`)

**Status enums used in the app**
- `Trek.status`: `Pending → Approved → Open → Closed / Ongoing → Completed`
- `Booking.status`: `Booked | Waitlisted | Cancelled | Completed`
- `User.status`: `active | blacklisted`

ER diagram: `docs/er-diagram.png` (see "Generating the ER diagram" below for
how to regenerate it).

## Project Structure

```
trekking-app/
├── app.py                  # application factory, registers blueprints
├── config.py                # SQLite URI, secret key
├── extensions.py            # shared db = SQLAlchemy() instance
├── models.py                 # User, StaffProfile, Trek, Booking
├── utils.py                  # login_required / role_required decorators
├── seed.py                   # creates DB tables + the Admin account
├── requirements.txt
├── routes/
│   ├── auth.py               # register, login, logout
│   ├── admin.py               # Admin dashboard & management
│   ├── staff.py                # Staff dashboard & trek management
│   └── user.py                # Browsing, booking, waitlist, history
├── templates/                 # Jinja2 + Bootstrap 5
├── static/css/style.css
└── instance/trekking.db       # auto-created — never hand-edited
```

## Milestones Completed


| # | Milestone                                       | Status |
|---|--------------------------------------------------|--------|
| 0 | GitHub Repository Setup                          | ✅ Done |
| 1 | Database Models and Schema Setup                 | ✅ Done |
| 2 | Authentication and Role-Based Access             | ✅ Done |
| 3 | Admin Dashboard and Management                   | ✅ Done |
| 4 | Trek Staff Dashboard and Trek Management         | ✅ Done |
| 5 | User Dashboard and Trek Booking System           | ✅ Done |
| 6 | Trek Booking History and Trek Status Tracking    | ✅ Done |

All 6 core milestones + Milestone 0 are complete. Optional enhancements
(API Integration, Charts, Frontend/Backend Validation polish, Responsive UI
polish, Flask-Login hardening) would be added later

## Getting Started (for a complete beginner)

### Prerequisites
- Python 3.10+ installed (`python3 --version` to check)
- Git installed
- A code editor — VS Code recommended

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/trekking-app.git
cd trekking-app
```

### 2. Create and activate a virtual environment
```bash
python3 -m venv venv

# macOS / Linux:
source venv/bin/activate
# Windows PowerShell:
venv\Scripts\Activate.ps1
```
You'll know it worked when your terminal prompt shows `(venv)` at the start.

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create the database (programmatically — do this exactly once)
```bash
python seed.py
```
This prints the Admin login credentials and creates `instance/trekking.db`.
**Never** create or edit this file with DB Browser for SQLite or any GUI tool —
the whole schema is defined in `models.py` and built via `db.create_all()`.

### 5. Run the app
```bash
python app.py
```
Open **http://127.0.0.1:5000** in your browser.

### 6. Log in
- **Admin:** `admin@trekapp.com` / `Admin@123` (change this password after first login in production)
- **Staff / User:** register from the app — staff accounts need Admin approval
  from `/admin/staff` before they can log in.

### 7. Try the core flow
1. As Admin: create a trek, register a staff account (separate browser/incognito), approve it, assign it to the trek.
2. As Staff: set the trek's status to `Open`.
3. As User: register, browse treks, book it.
4. Book the same trek with a second user account past its capacity → confirm the waitlist kicks in.

## Known Limitations
- SQLite is single-file and not built for concurrent writers at scale


See the project report (`report.pdf`) for the video link
# Smart Insurance System 🏥

A complete web-based insurance claims management system built with Flask + SQLite.

## Features
- Login system (Officer & Policyholder roles)
- Submit insurance claims
- Track claim status
- Officer review panel (Approve / Reject / Pending)
- Beautiful modern UI with Bootstrap 5

## How to Run

1. Install Flask:
   ```
   pip install flask
   ```

2. Run the app:
   ```
   python app.py
   ```

3. Open browser:
   ```
   http://127.0.0.1:5000
   ```

## Demo Login Accounts

| Role          | Username | Password |
|---------------|----------|----------|
| Officer/Admin | admin    | 123      |
| Policyholder  | john     | pass123  |

## Project Structure

```
Smart_Insurance_System/
├── app.py                    ← Flask backend
├── database.db               ← Auto-created SQLite DB
├── README.md
└── templates/
    ├── login.html            ← Login screen
    ├── dashboard.html        ← Policyholder dashboard
    ├── new_claim.html        ← Claim submission form
    ├── track_claims.html     ← Claim tracking screen
    └── officer_dashboard.html ← Officer review panel
```

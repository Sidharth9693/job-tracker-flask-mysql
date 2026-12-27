# Job Tracker Web App (Flask + MySQL)

Ek fresher-level full-stack project: login/signup, job add/edit/delete, status tracking, search aur filter.

## Folder Structure

```
job_tracker/
├── app.py              # main Flask code (routes + logic)
├── schema.sql          # MySQL database aur tables
├── requirements.txt    # Python libraries
├── templates/          # HTML pages
│   ├── base.html       # common layout (navbar, flash messages)
│   ├── login.html
│   ├── signup.html
│   ├── dashboard.html  # jobs ki list, search, filter
│   └── job_form.html   # add aur edit dono ke liye
└── static/
    └── style.css       # design
```

## Setup (Windows / Mac / Linux)

1. Python 3.10+ aur MySQL Server install karein.
2. Terminal me project folder kholein:
   ```
   python -m venv venv
   venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
   pip install -r requirements.txt
   ```
3. MySQL me `schema.sql` run karein (MySQL Workbench me file open karke bijli wala button).
4. `app.py` me `DB_CONFIG` me apna MySQL password daalein.
5. Chalayein: `python app.py`
6. Browser me kholein: http://127.0.0.1:5000

## Roadmap (14 din ka plan)

| Din | Kaam | Seekhne ko milega |
|-----|------|-------------------|
| 1 | Python, Flask basics, "Hello World" route | routes, templates |
| 2 | MySQL install, `schema.sql` banana, tables samajhna | SQL, primary/foreign key |
| 3 | Python se MySQL connect karna (`get_db`) | mysql-connector |
| 4 | Signup page + password hashing | forms, security |
| 5 | Login/Logout + session + `login_required` | authentication |
| 6 | Dashboard: jobs list dikhana (READ) | SELECT, Jinja loop |
| 7 | Add Job form (CREATE) | INSERT, form handling |
| 8 | Edit Job (UPDATE) | UPDATE, dynamic URL |
| 9 | Delete Job (DELETE) | POST method, confirm |
| 10 | Search aur status filter | LIKE, WHERE, GET params |
| 11 | Status count cards (GROUP BY) | aggregate queries |
| 12 | CSS se design sudharna, mobile responsive | CSS, flexbox/grid |
| 13 | Testing, bugs fix, validation | debugging |
| 14 | GitHub par upload + README + deploy (PythonAnywhere / Render) | Git, deployment |

## Interview me kya bolna hai

- "Maine Flask aur MySQL me full CRUD app banaya jisme user authentication hai."
- Passwords **hash** hokar store hote hain (plain nahi).
- SQL queries me `%s` placeholders hain, isliye **SQL Injection** se safe hai.
- Har query me `user_id` check hota hai, isliye ek user dusre ka data nahi dekh sakta.
- Database design: `users` aur `jobs` me **one-to-many** relationship (foreign key + ON DELETE CASCADE).

## Aage Badhane ke Ideas (extra marks)

- Job ka link / salary field
- Interview date ka reminder
- Status ka chart (Chart.js)
- CSV export
- Flask-WTF se CSRF protection
- Deploy karke live link resume me daalein

# SafarBombay — Mumbai Travel & Local Guide Website

A Flask website based on the supplied Safar Bombay Black Book PDF and the partially completed Flask ZIP. The original navy, gold and cream visual theme and bundled Mumbai destination photographs are retained. The original prototype's account and guide-booking placeholders have been extended into a working local demonstration.

## Main features

- Home page with hero banner, trip planner, featured places, gallery, benefits and Google Maps link.
- Explore page with 10 experience categories and instant filtering across Mumbai destinations.
- Separate Traveller and Local Guide registration.
- Login, logout, password hashing and SQLite storage.
- Traveller dashboard with booking history and payment status.
- Guide dashboard with tour publishing and booking request accept/decline actions.
- Find a Guide directory with search and individual guide profiles.
- Tour booking with date and traveller validation (1–6 people).
- Dummy payment and booking confirmation. **This is only a local simulation; no real payment gateway is connected and no money is charged.**
- Responsive layout for desktop, tablet and mobile.

## Folder structure

```text
safar_bombay_complete/
├── app.py
├── requirements.txt
├── run.bat
├── test_app.py
├── README.md
├── safar_bombay.db          # created automatically on first run
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── explore.html
│   ├── login.html
│   ├── signup.html
│   ├── guides.html
│   ├── guide_profile.html
│   ├── user_dashboard.html
│   ├── guide_dashboard.html
│   ├── payment.html
│   ├── payment_success.html
│   └── 404.html
└── static/
    ├── css/site.css
    ├── js/site.js
    ├── js/explore.js
    └── images/               # photographs bundled in the supplied ZIP
```

## Run on Windows

1. Extract the ZIP.
2. Open Command Prompt or PowerShell inside the extracted `safar_bombay_complete` folder.
3. Check Python is installed:

   ```bash
   python --version
   ```

4. Install Flask:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Start the website:

   ```bash
   python app.py
   ```

6. Open `http://127.0.0.1:5000/`.

You do **not** have to create a virtual environment to run the project. A virtual environment is optional. If you want one, run `python -m venv venv` and activate it before installing Flask.

## Demo login accounts

| Role | Email | Password |
|---|---|---|
| Traveller | `user@safarbombay.demo` | `user123` |
| Guide | `aarav.guide@safarbombay.demo` | `guide123` |
| Guide | `maya.guide@safarbombay.demo` | `guide123` |
| Guide | `kabir.guide@safarbombay.demo` | `guide123` |

Demo records are inserted automatically when the app starts for the first time.

## How to demonstrate the main flow

1. Open Home and Explore, then try the category filter.
2. Open **Find a Guide** and view a guide's profile and tours.
3. Sign in as the demo traveller using the credentials above.
4. Select a tour date and number of travellers (maximum six), then book.
5. Complete the dummy payment. The booking is marked Paid and Confirmed.
6. Open the traveller dashboard to show the booking receipt/status.
7. Log out and sign in as a guide. Publish a tour and review booking requests in the guide dashboard.

## Test the project

```bash
python test_app.py
```

The test script checks the main pages, demo logins, dashboard access and bundled image delivery.

## Important project notes

- SQLite database `safar_bombay.db` is generated automatically in the project folder.
- Passwords are stored as hashes, not plain text.
- The payment page is intentionally a dummy payment flow for college demonstration. Never enter real card or bank details.
- This is a student/local demonstration project. Before public deployment, change `SECRET_KEY`, add CSRF protection, secure cookies, production server configuration, privacy terms and a real payment provider if required.
- Destination content and guide profiles are sample/demo data and should be verified before real-world use.

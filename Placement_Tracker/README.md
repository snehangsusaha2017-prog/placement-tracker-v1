# Placement Tracker

A Flask app for students to browse placement interview questions, grouped by company and interview round. The browser refreshes the question list every 15 seconds from `database/Placement_Questions_Extracted.csv`.

## Folder layout

```text
PLACEMENT_TRACKER/
├── app.py
├── config.py
├── requirements.txt
├── database/
│   ├── students.csv
│   └── Placement_Questions_Extracted.csv
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   └── questions.html
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── images/
└── credentials/client_secret.json
```

## Set up

1. Create and activate a virtual environment, then install packages:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Add student records to `database/students.csv` using `Roll_Number,Student_Name,Email,Section,Specialization,Mentor`. The current sign-in checks the student's email and roll number together; this is temporary development verification, not production authentication.
3. The app reads `database/Placement_Questions_Extracted.csv` using `company,round,question` (an optional `date` column is also supported). Keep the header row and quote fields containing commas. The file is reread on dashboard and question API requests, and the browser refreshes the question list every 15 seconds.
4. Set a unique `SECRET_KEY` environment variable before deploying. The local default is only for development.
5. Start the app with `python app.py` and open `http://127.0.0.1:5000`.

`credentials/client_secret.json` is an empty placeholder and is ignored by Git. The current app reads the extracted CSV and does not yet use Google OAuth. To make Sheets edits flow through live, the CSV needs a trusted server-side sync job or the app needs a Google Sheets API integration; do not place Google credentials in browser code.

Before sharing the app publicly, use HTTPS, set a strong secret key, add real student accounts, and confirm the question CSV does not include student names or other private placement details.

# Task Manager

A Flask web app where each user can register, log in and manage their own to-do list. Tasks are stored in SQLite, passwords are hashed, and every user can only see their own tasks. There is also an "AI Suggest" button that sends your tasks to the OpenAI API and shows a priority suggestion.

**Live Demo:** https://flask-basic-app-l6zg.onrender.com

> The app runs on free hosting, so the first load can take 30 to 60 seconds. The database is a demo database and data may be reset when the app restarts.

## Screenshots

![Login page](screenshots/login.png)
![Tasks page](screenshots/tasks.png)

## Features

- Register, login and logout
- Passwords are hashed with Werkzeug, never stored as plain text
- Session based login, and pages are protected with a `login_required` decorator
- Each user sees only their own tasks (every query checks `user_id`)
- Add, edit, delete and mark tasks as done
- Flash messages for success and error cases
- JSON endpoints: `/api/tasks` and `/api/tasks/<id>`
- AI Suggest: sends your task titles to the OpenAI API and shows a suggested priority order (needs an API key with credits)
- Secrets are kept in environment variables, not in the code

## Tech Used

- Python
- Flask and Jinja2 templates
- SQLite
- Werkzeug (password hashing)
- python-dotenv
- OpenAI API
- HTML and CSS
- Git, GitHub and Render

## Project Structure

```
Flask.App/
├── main.py             # Flask app: routes, database and AI route
├── templates/
│   ├── index.html      # task list, add form, AI Suggest
│   ├── edit.html       # edit a task
│   ├── login.html
│   └── register.html
├── static/
│   └── style.css
├── screenshots/
├── requirements.txt
├── .gitignore
└── README.md
```

The SQLite database file (`task_app.db`) is created automatically when the app starts.

## How to Run Locally

1. Clone the repository
   ```
   git clone <https://github.com/sharmaji0as-source/Flask-basic-app.git>
   cd <Flask-basic-app>
   ```
2. Create and activate a virtual environment
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
   On Mac or Linux, use `source venv/bin/activate`.
3. Install the requirements
   ```
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the project folder
   ```
   SECRET_KEY=your_long_random_text
   OPENAI_API_KEY=your_openai_key
   ```
   The `OPENAI_API_KEY` is only needed for the AI Suggest button. The rest of the app works without it.
5. Start the app
   ```
   python main.py
   ```
6. Open `http://127.0.0.1:5000`, register a new account and log in.

## How It Works

1. A new user registers. The password is hashed before it is saved in the `users` table.
2. On login, the password is checked with `check_password_hash` and the user id is stored in the session.
3. Routes marked with `login_required` redirect to the login page if there is no user in the session.
4. Every task query uses `WHERE user_id = ?`, so one user cannot read, edit or delete another user's tasks.
5. All SQL queries use `?` placeholders to avoid SQL injection.
6. The AI Suggest route reads the user's tasks, joins the titles into one prompt and sends it to the OpenAI API. If the API call fails, the app shows an error message and keeps running.

## What I Learned

- Building a full Flask app with register, login and sessions
- Password hashing and per-user data protection
- CRUD operations with SQLite and safe SQL queries
- Jinja templates, flash messages and forms
- Keeping secrets in environment variables
- Calling an external API (OpenAI) with error handling
- Debugging a deployment (start command, requirements and environment variables)

## Limitations and Future Improvements

- The AI Suggest button needs an OpenAI API key with credits
- No CSRF protection yet (Flask-WTF can be added)
- No automated tests yet
- SQLite on free hosting is not permanent storage, so a hosted database (like PostgreSQL) would be better
- Split `main.py` into smaller files using Blueprints
- Search, due dates and task categories
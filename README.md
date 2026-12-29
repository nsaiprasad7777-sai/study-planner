# Study Planner

Keep track of study tasks and deadlines, and see how much you have finished.

## Start it
1. Install Python from python.org (on Windows, tick **Add Python to PATH**).
2. Unzip this folder.
3. Windows: double-click `start.bat`. Mac/Linux: run `sh start.sh`.
4. Your browser opens at http://127.0.0.1:5000. Click **Create an account**.

The first start needs the internet. Keep the black window open while using the app; close it to stop.

## Use it
- **Add a task**: type it, its subject and due date.
- **Mark done** raises your progress. **Undo**, **Edit** and **Delete** fix mistakes.
- Overdue tasks show in red; tasks due within 3 days are highlighted.

## What each file does
| File | Job |
|---|---|
| `app.py` | Starts the app, joins the parts, checks form tokens |
| `db.py` | Creates and opens the database |
| `auth.py` | Sign up, log in, log out; stores only password hashes |
| `tasks.py` | Dashboard sums; add, edit, finish, delete |
| `templates/base.html` | Header and messages shared by all pages |
| `templates/auth.html` | Log in and create account page |
| `templates/dashboard.html` | Progress, form and task list |
| `templates/edit.html` | Edit a task |
| `static/style.css` | Colours and layout |
| `requirements.txt` | What Python must install |

## How one click works
Browser sends the form -> `app.py` checks the token -> `tasks.py` checks you own the task
-> `planner.db` is updated -> the dashboard is redrawn.

## Good to know
- Your data is in `planner.db`. Copy it to back up. Never share `secret.key`.
- It runs on your own computer only. Putting it online needs a proper web server and HTTPS.
- There is no password reset.

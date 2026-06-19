# 🌙 Night Shift Health Tracker

A full web app with login, MySQL database, dashboard & graphs.

---

## Step-by-Step Setup Guide

### Step 1 — Create free MySQL database on Railway

1. Go to https://railway.app and sign up (free)
2. Click **New Project** → **Deploy MySQL**
3. Once created, click on the MySQL service
4. Go to **Variables** tab — copy these values:
   - `MYSQLHOST`
   - `MYSQLUSER`
   - `MYSQLPASSWORD`
   - `MYSQLDATABASE`
   - `MYSQLPORT`

---

### Step 2 — Upload code to GitHub

1. Create a new repository on https://github.com
2. Upload all these files:
   - `app.py`
   - `requirements.txt`
   - `Procfile`
   - `templates/auth.html`
   - `templates/app.html`

---

### Step 3 — Deploy on Render (free hosting)

1. Go to https://render.com and sign up
2. Click **New** → **Web Service**
3. Connect your GitHub repo
4. Set these settings:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Add **Environment Variables** (from Railway values):

| Key | Value |
|-----|-------|
| `MYSQL_HOST` | your Railway MYSQLHOST |
| `MYSQL_USER` | your Railway MYSQLUSER |
| `MYSQL_PASSWORD` | your Railway MYSQLPASSWORD |
| `MYSQL_DB` | your Railway MYSQLDATABASE |
| `SECRET_KEY` | any random string (e.g. `myapp123secret`) |

6. Click **Deploy**

---

### Step 4 — First time use

1. Render gives you a URL like `https://your-app.onrender.com`
2. Open it → click **Register** → create your account
3. Database tables are created automatically on first run
4. Start logging your habits!

---

## Features

- ✅ Secure login & registration
- ✅ Daily check-in form with all 12 habits
- ✅ Notes field for each day
- ✅ Dashboard with streak, best day, avg score
- ✅ Weekly ring chart & bar graph
- ✅ 30-day line chart in history
- ✅ All data stored in YOUR MySQL database

---

## Habits Tracked

| # | Habit |
|---|-------|
| 1 | Drink 2.5–3L Water |
| 2 | Sleep 7–8 Hours |
| 3 | 15–20 min Exercise |
| 4 | Eat 2 Eggs |
| 5 | Eat Fruit Daily |
| 6 | Brush Teeth Twice |
| 7 | Wash Face |
| 8 | Good Posture at Work |
| 9 | Stretch Every 2 Hours |
| 10 | Wash Feet After Work |
| 11 | Hair Oil (1–2×/week) |
| 12 | Hair Wash (2–3×/week) |

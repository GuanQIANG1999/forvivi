# For Vivi

For Vivi is a private, mobile-first romantic daily companion website for Vivi and her cat 可乐 / Cola. It is built with Flask, SQLite, Jinja2, HTML/CSS, and vanilla JavaScript.

## Features

- Daily Home Dashboard with date, time-based greeting, lucky color, snack, tiny task, Cola message, and 今日温柔值.
- Daily check-in with rich moods, energy level, personal note, tiny promise, mood replies, streaks, and recent timeline.
- Fortune system with 120+ built-in cards, rarity levels, lucky details, redraw animation, saved draws, and history.
- Cola Corner with CSS cat illustration, five interaction types, counters, rare responses, and saved event history.
- Message Garden with categories, floating note cards, filters, message bottle, and future letters.
- Vivi 的小盒子 with praise, tiny tasks, healing sentences, rewards, heart-button secret, and 摆烂许可证.
- Password-protected admin dashboard with stats, deletes, recent records, and JSON export.

## Local Setup

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Environment Variables

- `SECRET_KEY`: required for production sessions. Use a long random value.
- `ADMIN_PASSWORD`: required for production admin login.
- `PORT`: used automatically by Render/Railway and respected by `python app.py`.
- `APP_ENV=production`: optional explicit production marker.

Local development fallback:

- If no production-like environment is detected and `ADMIN_PASSWORD` is missing, admin login uses `forvivi-local-admin`.
- In production-like environments, missing `ADMIN_PASSWORD` disables admin login.

## Checks

```bash
python -m py_compile app.py content.py
```

Optional route smoke test after starting the server:

```bash
curl http://127.0.0.1:5000/
curl http://127.0.0.1:5000/checkin
curl http://127.0.0.1:5000/fortune
curl http://127.0.0.1:5000/cola
curl http://127.0.0.1:5000/garden
curl http://127.0.0.1:5000/box
```

## GitHub Setup

GitHub CLI was not available in the creation environment. To create and push the private repository manually:

```bash
winget install --id GitHub.cli
gh auth login
gh repo create forvivi --private --source . --remote origin --push
```

If the repo already exists:

```bash
git remote add origin https://github.com/YOUR_USERNAME/forvivi.git
git branch -M main
git push -u origin main
```

## Render Deployment

1. Push this repo to GitHub.
2. In Render, create a new Web Service from the repo.
3. Build command:

```bash
pip install -r requirements.txt
```

4. Start command:

```bash
gunicorn app:app
```

5. Add environment variables:

```bash
SECRET_KEY=your-long-random-secret
ADMIN_PASSWORD=your-admin-password
APP_ENV=production
```

## Railway Deployment

1. Push this repo to GitHub.
2. Create a new Railway project from the repo.
3. Set start command:

```bash
gunicorn app:app
```

4. Add `SECRET_KEY`, `ADMIN_PASSWORD`, and `APP_ENV=production`.

Railway provides `PORT` automatically.

## Custom Domain DNS

For Render:

1. Add your domain in the Render service settings.
2. For a root domain, add the DNS records Render shows, often an A/ALIAS/ANAME target depending on your DNS provider.
3. For a subdomain like `vivi.example.com`, add a CNAME to the Render hostname.
4. Wait for DNS propagation and Render certificate provisioning.

For Railway:

1. Add the custom domain in Railway service settings.
2. Add the CNAME or root-domain record Railway provides.
3. Wait for DNS propagation and certificate provisioning.

## Admin

Visit `/admin/login`.

Admin can:

- View full stats.
- View recent check-ins, garden messages, fortune draws, and Cola interactions.
- Delete records.
- Export all saved data as JSON at `/admin/export`.

## SQLite Persistence Notes

The database is stored in `instance/forvivi.sqlite3`.

On free or ephemeral hosting, local SQLite files may be reset during redeploys or restarts unless the platform provides persistent disk/volume storage. For a long-lived gift site, add persistent storage or periodically use the admin JSON export.

## Suggested Next Improvements

- Add a simple backup job for SQLite exports.
- Add a private passcode gate for all public pages if the site URL will be shared widely.
- Add calendar-style mood visualization.
- Add optional deployment storage configuration for Render persistent disks or Railway volumes.

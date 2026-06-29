# For Vivi

For Vivi is a private, mobile-first romantic daily companion website for Vivi and her cat 可乐 / Cola. It is built with Flask, SQLite, Jinja2, HTML/CSS, and vanilla JavaScript.

## Features

- Private Vivi login for the public gift pages.
- Daily dashboard, check-in, fortune, Cola Corner, Message Garden, and Vivi 的小盒子.
- Plan-based Travel section: `/travel` lists trips, and each `/travel/<plan-slug>` keeps its own route cards, journal entries, and postcards.
- High-level travel route cards only: no booking numbers, exact accommodation contact details, private emails, phone numbers, or sensitive itinerary records in public UI.
- Owner-only dashboard at `/owner/dashboard` for Guan to manage travel plans, travel entries, route cards, private notes, surprises, and exports.
- Existing admin dashboard remains separate at `/admin/login`.

## Local Setup

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Public Login

The public pages `/`, `/checkin`, `/fortune`, `/cola`, `/garden`, `/box`, `/history`, `/travel`, and `/travel/<plan-slug>` redirect to `/login` until Vivi signs in.

Local fallback credentials:

```text
username: vivichen
password: vivi_guan
```

Set production values with environment variables instead of relying on fallbacks.

In production-like environments, `SECRET_KEY` and `VIVI_PASSWORD` must be set. The local fallback password is intentionally disabled on hosted deployments.

## Owner Dashboard

Owner login:

```text
/owner/login
```

Local fallback:

```text
username: guan
password: guan-local-owner
```

Set `OWNER_PASSWORD` in production. If `OWNER_PASSWORD` is missing in a production-like environment, owner login is disabled.

Owner dashboard can:

- View overview stats and recent activity.
- Add/edit travel plans.
- View/filter/delete travel entries.
- Export all data, travel data, or message data as JSON.
- Add/edit/delete high-level route cards for each travel plan.
- Add Guan-only private notes that never appear publicly.
- Create hidden surprise messages for `/travel` or `/box`.

There is no owner dashboard link in the normal public UI.

## Environment Variables

- `SECRET_KEY`: required for production sessions.
- `VIVI_USERNAME`: username for the public gift login.
- `VIVI_PASSWORD`: password for the public gift login.
- `OWNER_USERNAME`: username for Guan's owner dashboard.
- `OWNER_PASSWORD`: password for Guan's owner dashboard.
- `ADMIN_PASSWORD`: password for `/admin/login`.
- `DATABASE_PATH`: optional SQLite path. Use this with a Render persistent disk, for example `/var/data/forvivi.sqlite3`.
- `PORT`: used automatically by Render/Railway and respected by `python app.py`.
- `APP_ENV=production`: optional explicit production marker.

Never commit a real `.env` file. Use `.env.example` as the template.

## Travel Privacy Notes

Public travel pages should stay high-level and safe:

- Do not add passport-like info.
- Do not add booking confirmation numbers.
- Do not add phone numbers or private emails.
- Do not add exact accommodation contact details.
- Do not paste raw itinerary exports into public templates.

Use `/owner/dashboard` for Guan-only private notes and surprise ideas.

## Checks

```bash
python -m py_compile app.py content.py
```

Useful route checks:

```bash
curl -I http://127.0.0.1:5000/login
curl -I http://127.0.0.1:5000/travel
curl -I http://127.0.0.1:5000/owner/login
curl -I http://127.0.0.1:5000/owner/dashboard
```

## Render Deployment

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
gunicorn app:app --bind 0.0.0.0:$PORT
```

Set:

```bash
SECRET_KEY=your-long-random-secret
VIVI_USERNAME=vivichen
VIVI_PASSWORD=your-private-vivi-password
OWNER_USERNAME=guan
OWNER_PASSWORD=your-private-owner-password
ADMIN_PASSWORD=your-admin-password
APP_ENV=production
```

For long-lived check-ins and travel memories on Render, add a persistent disk and set:

```bash
DATABASE_PATH=/var/data/forvivi.sqlite3
```

Without a persistent disk, Render's local filesystem can reset on deploys/restarts, so SQLite data may disappear. Use the owner JSON exports as an extra backup.

Photo uploads are intentionally not part of the launch version. Local uploads on Render need persistent storage or an external object store, and they add privacy/security/compression work. If photos become important later, prefer Cloudinary/S3-style storage or a private album link flow instead of storing raw uploads in the app container.

## Railway Deployment

Use the same start command:

```bash
gunicorn app:app --bind 0.0.0.0:$PORT
```

Add the same environment variables. Railway provides `PORT` automatically.

## Custom Domain DNS

For Render or Railway, add the custom domain in the service settings, then create the DNS record the platform provides. Use CNAME for subdomains and the platform-recommended A/ALIAS/ANAME record for root domains.

## SQLite Persistence Notes

By default, the database is stored in `instance/forvivi.sqlite3`. In production, set `DATABASE_PATH` if the database should live on mounted persistent storage.

On free or ephemeral hosting, local SQLite files may be reset during redeploys or restarts unless the platform provides persistent disk/volume storage. For a long-lived gift site, add persistent storage or periodically use the owner/admin JSON exports.

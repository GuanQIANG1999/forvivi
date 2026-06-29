# For Vivi Agent Notes

- Keep the UI mobile-first, warm, polished, and emotionally gentle.
- Preserve the Chinese romantic/cute tone; small English labels like "For Vivi" are okay.
- Do not add image upload, file upload, or heavy frontend frameworks.
- Preserve the public `/login` gate for the gift pages; keep admin auth separate.
- Keep `/travel` public data high-level only; sensitive itinerary, booking, contact, or Guan-only notes belong only in owner/admin exports or owner dashboard.
- Keep owner routes hidden from normal UI and protected by owner session auth.
- Keep dependencies minimal: Flask, SQLite, Jinja2, vanilla JS, CSS.
- Escape and validate user-generated text. Text and emoji only.
- Run `python -m py_compile app.py content.py` after code changes.
- Smoke-test important routes when possible.
- Update `README.md` whenever deployment behavior, environment variables, or admin behavior changes.

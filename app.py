import json
import hmac
import os
import random
import re
import sqlite3
from datetime import date, datetime, time, timedelta
from functools import wraps
from pathlib import Path
from zoneinfo import ZoneInfo

from flask import (
    abort,
    Flask,
    Response,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from content import (
    BOX_HEART_MESSAGES,
    BOX_CERTIFICATES,
    COLA_TRAVEL_COMMENTS,
    COLA_ACTIONS,
    COLA_DAILY_MESSAGES,
    COLA_STATUSES,
    DAILY_KEYWORDS,
    DAILY_SENTENCES,
    FORTUNE_CARDS,
    GARDEN_TAGS,
    HEALING_SENTENCES,
    LUCKY_COLORS,
    LUCKY_SNACKS,
    MINI_TASKS,
    MOODS,
    CLOUD_OBSERVATIONS,
    COLA_GUARDIAN_SPELLS,
    GOOD_LUCK_STICKERS,
    MILK_TEA_COUPONS,
    OUTDOOR_ADVENTURES,
    OUTDOOR_MOMENTS,
    PRAISE_SENTENCES,
    RARITY_META,
    REWARDS,
    ROUTE_GENTLE_MESSAGES,
    TRAVEL_BRAVE_PRAISE,
    TRAVEL_MOODS,
    TRAVEL_POSTCARDS,
    TRAVEL_PROMPTS,
    TRAVEL_ROUTE_CARDS,
    TRAVEL_SAFETY_REMINDERS,
    TRAVEL_TAGS,
    TROPICAL_COPY_SNIPPETS,
    WALK_REASONS,
)

BASE_DIR = Path(__file__).resolve().parent
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
APP_TIMEZONE = ZoneInfo("America/Vancouver")
ADMIN_FALLBACK_PASSWORD = "forvivi-local-admin"
VIVI_FALLBACK_USERNAME = "vivichen"
VIVI_FALLBACK_PASSWORD = "vivi_guan"
OWNER_FALLBACK_USERNAME = "guan"
OWNER_FALLBACK_PASSWORD = "guan-local-owner"
DEV_SECRET_KEY = "dev-forvivi-change-this-secret"
PROTECTED_ENDPOINTS = {
    "index",
    "checkin",
    "fortune",
    "cola",
    "garden",
    "box",
    "travel",
    "travel_plan",
    "history",
}


def is_production_like():
    return bool(
        os.environ.get("RENDER")
        or os.environ.get("RAILWAY_ENVIRONMENT")
        or os.environ.get("PORT")
        or os.environ.get("APP_ENV", "").lower() == "production"
    )


def get_secret_key():
    configured = os.environ.get("SECRET_KEY")
    if configured:
        return configured
    if is_production_like():
        raise RuntimeError("SECRET_KEY is required in production.")
    return DEV_SECRET_KEY


app = Flask(__name__, instance_relative_config=True)
app.config.update(
    SECRET_KEY=get_secret_key(),
    DATABASE=os.environ.get(
        "DATABASE_PATH",
        str(Path(app.instance_path) / "forvivi.sqlite3"),
    ),
)
Path(app.instance_path).mkdir(parents=True, exist_ok=True)
Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _has_column(db, table, column):
    rows = db.execute(f"PRAGMA table_info({table})").fetchall()
    return column in {row["name"] for row in rows}


def _ensure_column(db, table, column, ddl):
    if not _has_column(db, table, column):
        db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")


def init_db():
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mood TEXT NOT NULL,
            mood_label TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT '',
            energy INTEGER NOT NULL DEFAULT 3,
            promise TEXT NOT NULL DEFAULT '',
            reply TEXT NOT NULL DEFAULT '',
            mini_action TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS garden_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tag TEXT NOT NULL,
            content TEXT NOT NULL,
            response TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS cola_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            response TEXT NOT NULL DEFAULT '',
            rarity TEXT NOT NULL DEFAULT 'normal',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS fortune_draws (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fortune_id TEXT NOT NULL,
            title TEXT NOT NULL,
            rarity TEXT NOT NULL,
            category TEXT NOT NULL,
            main_sentence TEXT NOT NULL,
            lucky_color TEXT NOT NULL,
            lucky_number INTEGER NOT NULL,
            lucky_snack TEXT NOT NULL,
            mini_task TEXT NOT NULL,
            cola_comment TEXT NOT NULL,
            closing_line TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS box_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS travel_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            subtitle TEXT NOT NULL DEFAULT '',
            date_range TEXT NOT NULL DEFAULT '',
            destination TEXT NOT NULL DEFAULT '',
            emoji TEXT NOT NULL DEFAULT '🧳',
            status TEXT NOT NULL DEFAULT 'active',
            cover_note TEXT NOT NULL DEFAULT '',
            is_active INTEGER NOT NULL DEFAULT 1,
            sort_order INTEGER NOT NULL DEFAULT 100,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS travel_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_id INTEGER,
            entry_date TEXT NOT NULL,
            location TEXT NOT NULL,
            mood TEXT NOT NULL,
            mood_label TEXT NOT NULL,
            weather TEXT NOT NULL DEFAULT '',
            energy INTEGER NOT NULL DEFAULT 3,
            tags TEXT NOT NULL DEFAULT '[]',
            content TEXT NOT NULL,
            highlight TEXT NOT NULL DEFAULT '',
            difficulty TEXT NOT NULL DEFAULT '',
            remember_text TEXT NOT NULL DEFAULT '',
            cola_reply TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS travel_postcards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_id INTEGER,
            title TEXT NOT NULL,
            location TEXT NOT NULL DEFAULT '',
            content TEXT NOT NULL,
            cola_comment TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS itinerary_route_cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_id INTEGER,
            date_range TEXT NOT NULL DEFAULT '',
            title TEXT NOT NULL,
            location TEXT NOT NULL DEFAULT '',
            emoji TEXT NOT NULL DEFAULT '📍',
            vibe TEXT NOT NULL DEFAULT '',
            tiny_note TEXT NOT NULL DEFAULT '',
            prompt TEXT NOT NULL DEFAULT '',
            private_note TEXT NOT NULL DEFAULT '',
            surprise_idea TEXT NOT NULL DEFAULT '',
            sort_order INTEGER NOT NULL DEFAULT 100,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS owner_private_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS surprise_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            unlock_date TEXT NOT NULL DEFAULT '',
            target_page TEXT NOT NULL DEFAULT 'travel',
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        """
    )
    _ensure_column(db, "checkins", "energy", "INTEGER NOT NULL DEFAULT 3")
    _ensure_column(db, "checkins", "promise", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "checkins", "reply", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "checkins", "mini_action", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "garden_messages", "response", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "cola_events", "response", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "cola_events", "rarity", "TEXT NOT NULL DEFAULT 'normal'")
    _ensure_column(db, "travel_entries", "plan_id", "INTEGER")
    _ensure_column(db, "travel_postcards", "plan_id", "INTEGER")
    _ensure_column(db, "itinerary_route_cards", "plan_id", "INTEGER")
    default_plan_id = ensure_default_travel_plan(db)
    seed_default_route_cards(db, default_plan_id)
    attach_orphaned_travel_records(db, default_plan_id)
    db.commit()


def ensure_default_travel_plan(db):
    timestamp = now_iso()
    plan = db.execute(
        "SELECT id FROM travel_plans WHERE slug = ?",
        ("central-america-2026",),
    ).fetchone()
    if plan:
        return plan["id"]
    cursor = db.execute(
        """
        INSERT INTO travel_plans (
            slug, title, subtitle, date_range, destination, emoji, status,
            cover_note, is_active, sort_order, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
        """,
        (
            "central-america-2026",
            "Central America 2026",
            "Vivi 和朋友的火山、云雾森林、丛林与海岛路线",
            "2026年7月9日-7月27日",
            "Costa Rica / Panama",
            "🌴",
            "active",
            "这次旅行是第一个独立计划；以后新的旅行也会在这里拥有自己的路线和记忆。",
            10,
            timestamp,
            timestamp,
        ),
    )
    return cursor.lastrowid


def attach_orphaned_travel_records(db, default_plan_id):
    for table in ("travel_entries", "travel_postcards", "itinerary_route_cards"):
        db.execute(
            f"UPDATE {table} SET plan_id = ? WHERE plan_id IS NULL",
            (default_plan_id,),
        )


def seed_default_route_cards(db, default_plan_id=None):
    existing = db.execute("SELECT COUNT(*) AS c FROM itinerary_route_cards").fetchone()["c"]
    if existing:
        return
    default_plan_id = default_plan_id or ensure_default_travel_plan(db)
    timestamp = now_iso()
    for card in TRAVEL_ROUTE_CARDS:
        db.execute(
            """
            INSERT INTO itinerary_route_cards (
                plan_id, date_range, title, location, emoji, vibe, tiny_note, prompt,
                sort_order, is_active, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
            """,
            (
                default_plan_id,
                card["date_range"],
                card["title"],
                card["location"],
                card["emoji"],
                card["vibe"],
                card["tiny_note"],
                card["prompt"],
                card["sort_order"],
                timestamp,
                timestamp,
            ),
        )


def now_vancouver():
    return datetime.now(APP_TIMEZONE).replace(microsecond=0)


def today_vancouver():
    return now_vancouver().date()


def now_iso():
    return now_vancouver().replace(tzinfo=None).isoformat()


def today_range():
    start = datetime.combine(today_vancouver(), time.min)
    end = start + timedelta(days=1)
    return start.isoformat(), end.isoformat()


def get_daily_seed(day=None):
    day_key = (day or today_vancouver()).isoformat()
    return sum((index + 1) * ord(char) for index, char in enumerate(day_key))


def random_choice_by_seed(items, seed, salt=0):
    if not items:
        return None
    return items[(seed + salt * 97) % len(items)]


def get_time_greeting():
    hour = now_vancouver().hour
    if 5 <= hour < 11:
        return "早安 Vivi，今天也要被温柔对待"
    if 11 <= hour < 17:
        return "午安 Vivi，记得好好吃饭"
    if 17 <= hour < 23:
        return "晚上好 Vivi，今天辛苦啦"
    return "夜深啦，Vivi 可以慢慢放松一下"


def get_daily_profile(day=None):
    current_day = day or today_vancouver()
    seed = get_daily_seed(current_day)
    warmth = 55 + (seed % 46)
    hour = now_vancouver().hour
    if 5 <= hour < 11:
        ambience = "morning"
    elif 11 <= hour < 17:
        ambience = "day"
    elif 17 <= hour < 23:
        ambience = "evening"
    else:
        ambience = "night"
    return {
        "date": current_day,
        "seed": seed,
        "ambience": ambience,
        "greeting": get_time_greeting(),
        "keyword": random_choice_by_seed(DAILY_KEYWORDS, seed, 1),
        "lucky_color": random_choice_by_seed(LUCKY_COLORS, seed, 2),
        "lucky_snack": random_choice_by_seed(LUCKY_SNACKS, seed, 3),
        "lucky_sentence": random_choice_by_seed(DAILY_SENTENCES, seed, 4),
        "mini_task": random_choice_by_seed(MINI_TASKS, seed, 5),
        "cola_message": random_choice_by_seed(COLA_DAILY_MESSAGES, seed, 6),
        "cola_status": random_choice_by_seed(COLA_STATUSES, seed, 7),
        "outdoor_moment": random_choice_by_seed(OUTDOOR_MOMENTS, seed, 8),
        "sunlight": 45 + ((seed * 3) % 56),
        "breeze": random_choice_by_seed(["向花园吹", "向湖边吹", "向 Vivi 吹", "向可乐小窝吹", "向月亮吹"], seed, 9),
        "warmth": warmth,
    }


def sanitize_text(value):
    value = CONTROL_CHARS.sub("", value or "")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.strip() for line in value.split("\n")]
    cleaned = "\n".join(line for line in lines if line)
    return cleaned.strip()


def validate_length(value, limit):
    return len(value or "") <= limit


def calculate_streak(db=None):
    db = db or get_db()
    rows = db.execute(
        "SELECT DISTINCT substr(created_at, 1, 10) AS day "
        "FROM checkins ORDER BY day DESC"
    ).fetchall()
    if not rows:
        return 0

    days = [date.fromisoformat(row["day"]) for row in rows]
    today = today_vancouver()
    if days[0] == today:
        expected = today
    elif days[0] == today - timedelta(days=1):
        expected = today - timedelta(days=1)
    else:
        return 0

    streak = 0
    for day in days:
        if day == expected:
            streak += 1
            expected -= timedelta(days=1)
        else:
            break
    return streak


def get_stats(db=None):
    db = db or get_db()
    total_checkins = db.execute("SELECT COUNT(*) AS c FROM checkins").fetchone()["c"]
    total_messages = db.execute(
        "SELECT COUNT(*) AS c FROM garden_messages"
    ).fetchone()["c"]
    total_cola = db.execute("SELECT COUNT(*) AS c FROM cola_events").fetchone()["c"]

    mood_row = db.execute(
        "SELECT mood_label, COUNT(*) AS c FROM checkins "
        "GROUP BY mood_label ORDER BY c DESC, mood_label LIMIT 1"
    ).fetchone()
    tag_row = db.execute(
        "SELECT tag, COUNT(*) AS c FROM garden_messages "
        "GROUP BY tag ORDER BY c DESC, tag LIMIT 1"
    ).fetchone()
    energy_row = db.execute(
        "SELECT AVG(energy) AS avg_energy FROM checkins"
    ).fetchone()

    most_used_tag = None
    if tag_row:
        most_used_tag = GARDEN_TAGS.get(tag_row["tag"], {}).get("label", tag_row["tag"])

    return {
        "total_checkins": total_checkins,
        "total_messages": total_messages,
        "total_cola": total_cola,
        "streak": calculate_streak(db),
        "most_common_mood": mood_row["mood_label"] if mood_row else "还没有",
        "average_energy": round(energy_row["avg_energy"], 1)
        if energy_row and energy_row["avg_energy"] is not None
        else None,
        "most_used_category": most_used_tag or "还没有",
    }


def pick_mood_reply(mood_key):
    mood = MOODS[mood_key]
    seed = get_daily_seed() + random.randint(0, 999)
    reply = random_choice_by_seed(mood["replies"], seed, 3)
    return reply


def pick_mood_action(mood_key):
    mood = MOODS[mood_key]
    actions = mood.get("mini_actions") or [mood["mini_action"]]
    seed = get_daily_seed() + random.randint(0, 999)
    return random_choice_by_seed(actions, seed, 5)


def weighted_fortune_choice():
    weights = []
    for card in FORTUNE_CARDS:
        if card["rarity"] == "HIDDEN":
            weights.append(1)
        elif card["rarity"] == "UR":
            weights.append(2)
        elif card["rarity"] == "SSR":
            weights.append(4)
        elif card["rarity"] == "SR":
            weights.append(12)
        elif card["rarity"] == "R":
            weights.append(26)
        else:
            weights.append(58)
    return random.choices(FORTUNE_CARDS, weights=weights, k=1)[0]


def store_fortune(card):
    db = get_db()
    db.execute(
        """
        INSERT INTO fortune_draws (
            fortune_id, title, rarity, category, main_sentence, lucky_color,
            lucky_number, lucky_snack, mini_task, cola_comment, closing_line, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            card["id"],
            card["title"],
            card["rarity"],
            card["category"],
            card["main"],
            card["lucky_color"],
            card["lucky_number"],
            card["lucky_snack"],
            card["mini_task"],
            card["cola_comment"],
            card["closing"],
            now_iso(),
        ),
    )
    db.commit()


def row_to_fortune(row):
    if not row:
        return None
    return {
        "id": row["fortune_id"],
        "title": row["title"],
        "rarity": row["rarity"],
        "category": row["category"],
        "main": row["main_sentence"],
        "lucky_color": row["lucky_color"],
        "lucky_number": row["lucky_number"],
        "lucky_snack": row["lucky_snack"],
        "mini_task": row["mini_task"],
        "cola_comment": row["cola_comment"],
        "closing": row["closing_line"],
        "created_at": row["created_at"],
    }


def get_admin_password():
    configured = os.environ.get("ADMIN_PASSWORD")
    if configured:
        return configured
    if is_production_like():
        return None
    return ADMIN_FALLBACK_PASSWORD


def get_vivi_credentials():
    username = os.environ.get("VIVI_USERNAME", VIVI_FALLBACK_USERNAME)
    password = os.environ.get("VIVI_PASSWORD")
    if password:
        return username, password, False
    if is_production_like():
        return username, None, False
    return username, VIVI_FALLBACK_PASSWORD, True


def get_owner_credentials():
    username = os.environ.get("OWNER_USERNAME", OWNER_FALLBACK_USERNAME)
    password = os.environ.get("OWNER_PASSWORD")
    if password:
        return username, password, False
    if is_production_like():
        return username, None, False
    return username, OWNER_FALLBACK_PASSWORD, True


def safe_next_url(value):
    if value and value.startswith("/") and not value.startswith("//"):
        return value
    return url_for("index")


@app.before_request
def require_vivi_login():
    if request.endpoint in PROTECTED_ENDPOINTS and not session.get("vivi_logged_in"):
        return redirect(url_for("login", next=request.full_path.rstrip("?")))
    return None


def require_owner(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("owner_logged_in"):
            flash("请先进入 Guan 的私密控制台。", "error")
            return redirect(url_for("owner_login"))
        return view(*args, **kwargs)

    return wrapped


def require_admin(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("请先登录小后台。", "error")
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)

    return wrapped


def rows_as_dicts(rows):
    return [dict(row) for row in rows]


def slugify(value, fallback="trip"):
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")
    return slug or fallback


def unique_travel_slug(db, raw_value, existing_id=None):
    base_slug = slugify(raw_value, f"trip-{today_vancouver().year}")
    slug = base_slug
    suffix = 2
    while True:
        row = db.execute("SELECT id FROM travel_plans WHERE slug = ?", (slug,)).fetchone()
        if not row or (existing_id and row["id"] == existing_id):
            return slug
        slug = f"{base_slug}-{suffix}"
        suffix += 1


def get_default_travel_plan(db=None):
    db = db or get_db()
    return db.execute(
        "SELECT * FROM travel_plans ORDER BY sort_order, id LIMIT 1"
    ).fetchone()


def get_travel_plan_by_slug(slug, active_only=True):
    query = "SELECT * FROM travel_plans WHERE slug = ?"
    params = [slug]
    if active_only:
        query += " AND is_active = 1"
    return get_db().execute(query, params).fetchone()


def coerce_plan_id(db, raw_value):
    try:
        plan_id = int(raw_value or 0)
    except ValueError:
        plan_id = 0
    if plan_id:
        row = db.execute("SELECT id FROM travel_plans WHERE id = ?", (plan_id,)).fetchone()
        if row:
            return row["id"]
    default_plan = get_default_travel_plan(db)
    return default_plan["id"] if default_plan else ensure_default_travel_plan(db)


def get_travel_plan_summaries(db=None, include_inactive=False):
    db = db or get_db()
    where = "" if include_inactive else "WHERE p.is_active = 1"
    return db.execute(
        f"""
        SELECT
            p.*,
            (SELECT COUNT(*) FROM travel_entries e WHERE e.plan_id = p.id) AS entry_count,
            (SELECT COUNT(*) FROM itinerary_route_cards r WHERE r.plan_id = p.id) AS route_count,
            (SELECT COUNT(*) FROM travel_postcards pc WHERE pc.plan_id = p.id) AS postcard_count,
            (
                SELECT e.location FROM travel_entries e
                WHERE e.plan_id = p.id
                ORDER BY e.entry_date DESC, e.created_at DESC LIMIT 1
            ) AS latest_location,
            (
                SELECT e.entry_date FROM travel_entries e
                WHERE e.plan_id = p.id
                ORDER BY e.entry_date DESC, e.created_at DESC LIMIT 1
            ) AS latest_entry_date
        FROM travel_plans p
        {where}
        ORDER BY p.sort_order, p.id
        """
    ).fetchall()


def encode_tags(tags):
    safe_tags = [tag for tag in tags if tag in TRAVEL_TAGS]
    return json.dumps(safe_tags, ensure_ascii=False)


def decode_tags(value):
    try:
        tags = json.loads(value or "[]")
    except json.JSONDecodeError:
        tags = []
    return [tag for tag in tags if tag in TRAVEL_TAGS]


def travel_entry_to_dict(row):
    data = dict(row)
    data["tag_list"] = decode_tags(data.get("tags"))
    return data


def validate_travel_lengths(content, highlight, difficulty, remember_text):
    return (
        validate_length(content, 800)
        and validate_length(highlight, 200)
        and validate_length(difficulty, 200)
        and validate_length(remember_text, 200)
    )


def generate_travel_cola_reply(mood_key, tags):
    mood = TRAVEL_MOODS.get(mood_key, {})
    tag_hint = f"「{tags[0]}」" if tags else "这段路"
    seed = get_daily_seed() + random.randint(0, 999)
    base = random_choice_by_seed(COLA_TRAVEL_COMMENTS, seed, 2)
    if mood:
        return f"{base} 可乐补充：Vivi 今天的「{mood['label']}」和{tag_hint}都被远程守护啦。"
    return base


def generate_travel_postcard(location=""):
    seed = get_daily_seed() + random.randint(0, 999)
    content = random_choice_by_seed(TRAVEL_POSTCARDS, seed, 1)
    vibe = random_choice_by_seed(TROPICAL_COPY_SNIPPETS, seed, 2)
    cola = random_choice_by_seed(COLA_TRAVEL_COMMENTS, seed, 3)
    closing = random_choice_by_seed(
        ["寄给今天的 Vivi，也寄给远方的可乐。", "这张明信片会把海风保存久一点。", "愿 Vivi 安全、自由、被温柔保护。"],
        seed,
        4,
    )
    title = "今日旅行明信片"
    if "：" in content:
        title, content = content.split("：", 1)
    return {
        "title": title,
        "location": location or "海岛与丛林之间",
        "content": f"{vibe}{content}",
        "cola_comment": f"{cola} {closing}",
    }


def get_active_surprises(target_page):
    today_key = today_vancouver().isoformat()
    return get_db().execute(
        """
        SELECT * FROM surprise_messages
        WHERE is_active = 1
          AND target_page = ?
          AND (unlock_date = '' OR unlock_date <= ?)
        ORDER BY unlock_date ASC, id DESC
        """,
        (target_page, today_key),
    ).fetchall()


def get_owner_stats(db=None):
    db = db or get_db()
    stats = get_stats(db)
    travel_plans = db.execute("SELECT COUNT(*) AS c FROM travel_plans").fetchone()["c"]
    travel_total = db.execute("SELECT COUNT(*) AS c FROM travel_entries").fetchone()["c"]
    latest_location_row = db.execute(
        "SELECT location FROM travel_entries ORDER BY entry_date DESC, created_at DESC LIMIT 1"
    ).fetchone()
    fortune_total = db.execute("SELECT COUNT(*) AS c FROM fortune_draws").fetchone()["c"]
    rare_cola = db.execute(
        "SELECT COUNT(*) AS c FROM cola_events WHERE rarity IN ('rare', 'super_rare')"
    ).fetchone()["c"]
    postcards = db.execute("SELECT COUNT(*) AS c FROM travel_postcards").fetchone()["c"]
    tag_counts = {}
    for row in db.execute("SELECT tags FROM travel_entries").fetchall():
        for tag in decode_tags(row["tags"]):
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    most_common_travel_tag = "还没有"
    if tag_counts:
        most_common_travel_tag = sorted(tag_counts.items(), key=lambda item: (-item[1], item[0]))[0][0]
    stats.update(
        {
            "total_fortunes": fortune_total,
            "total_travel_plans": travel_plans,
            "total_travel_entries": travel_total,
            "latest_travel_location": latest_location_row["location"] if latest_location_row else "还没有",
            "most_common_travel_tag": most_common_travel_tag,
            "rare_cola_count": rare_cola,
            "saved_postcards": postcards,
        }
    )
    return stats


def build_export_payload(include_private=False):
    db = get_db()
    payload = {
        "exported_at": now_iso(),
        "stats": get_owner_stats(db),
        "checkins": rows_as_dicts(db.execute("SELECT * FROM checkins ORDER BY created_at DESC").fetchall()),
        "garden_messages": rows_as_dicts(db.execute("SELECT * FROM garden_messages ORDER BY created_at DESC").fetchall()),
        "fortune_draws": rows_as_dicts(db.execute("SELECT * FROM fortune_draws ORDER BY created_at DESC").fetchall()),
        "cola_events": rows_as_dicts(db.execute("SELECT * FROM cola_events ORDER BY created_at DESC").fetchall()),
        "travel_plans": rows_as_dicts(db.execute("SELECT * FROM travel_plans ORDER BY sort_order, id").fetchall()),
        "travel_entries": rows_as_dicts(db.execute("SELECT * FROM travel_entries ORDER BY entry_date DESC, created_at DESC").fetchall()),
        "travel_postcards": rows_as_dicts(db.execute("SELECT * FROM travel_postcards ORDER BY created_at DESC").fetchall()),
    }
    if include_private:
        payload["route_cards"] = rows_as_dicts(db.execute("SELECT * FROM itinerary_route_cards ORDER BY sort_order, id").fetchall())
        payload["owner_private_notes"] = rows_as_dicts(db.execute("SELECT * FROM owner_private_notes ORDER BY created_at DESC").fetchall())
        payload["surprise_messages"] = rows_as_dicts(db.execute("SELECT * FROM surprise_messages ORDER BY created_at DESC").fetchall())
    return payload


def json_download(payload, filename):
    return Response(
        json.dumps(payload, ensure_ascii=False, indent=2),
        mimetype="application/json; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


def get_cola_counts(db=None):
    db = db or get_db()
    start, end = today_range()
    today_total = db.execute(
        "SELECT COUNT(*) AS c FROM cola_events WHERE created_at >= ? AND created_at < ?",
        (start, end),
    ).fetchone()["c"]
    today_pet = db.execute(
        "SELECT COUNT(*) AS c FROM cola_events "
        "WHERE action = 'pet' AND created_at >= ? AND created_at < ?",
        (start, end),
    ).fetchone()["c"]
    total_feed = db.execute(
        "SELECT COUNT(*) AS c FROM cola_events WHERE action = 'feed'"
    ).fetchone()["c"]
    guard_events = db.execute(
        "SELECT COUNT(*) AS c FROM cola_events WHERE action = 'guard'"
    ).fetchone()["c"]
    all_events = db.execute("SELECT COUNT(*) AS c FROM cola_events").fetchone()["c"]
    today_signal = db.execute(
        "SELECT COUNT(*) AS c FROM cola_events "
        "WHERE action = 'signal' AND created_at >= ? AND created_at < ?",
        (start, end),
    ).fetchone()["c"]
    rare_count = db.execute(
        "SELECT COUNT(*) AS c FROM cola_events WHERE rarity IN ('rare', 'super_rare')"
    ).fetchone()["c"]
    return {
        "today_total": today_total,
        "today_pet": today_pet,
        "total_interactions": all_events,
        "total_feed": total_feed,
        "guard_value": guard_events * 3 + all_events,
        "today_signal": today_signal,
        "rare_count": rare_count,
    }


def remember_box_event(db, kind, content):
    if not content:
        return
    start, end = today_range()
    exists = db.execute(
        """
        SELECT id FROM box_events
        WHERE kind = ? AND content = ? AND created_at >= ? AND created_at < ?
        LIMIT 1
        """,
        (kind, content, start, end),
    ).fetchone()
    if exists:
        return
    db.execute(
        "INSERT INTO box_events (kind, content, created_at) VALUES (?, ?, ?)",
        (kind, content, now_iso()),
    )


@app.context_processor
def inject_globals():
    nav_items = [
        {"endpoint": "index", "label": "Home", "icon": "⌂"},
        {"endpoint": "checkin", "label": "打卡", "icon": "♡"},
        {"endpoint": "fortune", "label": "抽签", "icon": "✦"},
        {"endpoint": "cola", "label": "可乐", "icon": "🐾"},
        {"endpoint": "garden", "label": "花园", "icon": "✿"},
        {"endpoint": "travel", "label": "旅行", "icon": "✈"},
        {"endpoint": "box", "label": "小盒子", "icon": "▣"},
    ]
    return {
        "nav_items": nav_items,
        "admin_logged_in": session.get("admin_logged_in", False),
        "vivi_logged_in": session.get("vivi_logged_in", False),
        "rarity_meta": RARITY_META,
        "current_year": now_vancouver().year,
    }


@app.template_filter("friendly_datetime")
def friendly_datetime(value):
    if not value:
        return ""
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return value
    return dt.strftime("%m月%d日 %H:%M")


@app.template_filter("friendly_date")
def friendly_date(value):
    if isinstance(value, date):
        return value.strftime("%Y年%m月%d日")
    return value


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("vivi_logged_in"):
        return redirect(url_for("index"))

    next_url = safe_next_url(request.values.get("next"))
    if request.method == "POST":
        expected_username, expected_password, _fallback_enabled = get_vivi_credentials()
        if not expected_password:
            flash("生产环境缺少 VIVI_PASSWORD，Vivi 小宇宙暂时关闭。", "error")
            return redirect(url_for("login", next=next_url))
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if hmac.compare_digest(username, expected_username) and hmac.compare_digest(
            password, expected_password
        ):
            session["vivi_logged_in"] = True
            flash("欢迎回来，Vivi 的小宇宙已经打开。", "success")
            return redirect(next_url)
        flash("密码好像没有对上，再轻轻试一次。", "error")

    return render_template("login.html", next_url=next_url)


@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.pop("vivi_logged_in", None)
    flash("小宇宙已经轻轻合上。", "success")
    return redirect(url_for("login"))


@app.route("/")
def index():
    db = get_db()
    profile = get_daily_profile()
    stats = get_stats(db)
    latest_checkin = db.execute(
        "SELECT * FROM checkins ORDER BY created_at DESC LIMIT 1"
    ).fetchone()
    latest_fortune = db.execute(
        "SELECT * FROM fortune_draws ORDER BY created_at DESC LIMIT 1"
    ).fetchone()
    future_letter = None
    if profile["seed"] % 3 == 0:
        future_letter = db.execute(
            "SELECT * FROM garden_messages WHERE tag = 'future' ORDER BY RANDOM() LIMIT 1"
        ).fetchone()

    quick_cards = [
        {
            "endpoint": "checkin",
            "title": "今日打卡",
            "text": "把 Vivi 的心情轻轻放好",
            "icon": "🩷",
        },
        {
            "endpoint": "fortune",
            "title": "今日抽签",
            "text": "召唤一点专属好运",
            "icon": "✨",
        },
        {
            "endpoint": "cola",
            "title": "可乐小窝",
            "text": "猫猫守护正在营业",
            "icon": "🐱",
        },
        {
            "endpoint": "garden",
            "title": "心情花园",
            "text": "写下碎碎念和小纸条",
            "icon": "🌷",
        },
        {
            "endpoint": "travel",
            "title": "旅行手帐",
            "text": "把海风、丛林和小小勇敢都装起来",
            "icon": "🧳",
        },
        {
            "endpoint": "box",
            "title": "Vivi 的小盒子",
            "text": "夸夸、奖励和摆烂许可",
            "icon": "🎁",
        },
        {
            "endpoint": "history",
            "title": "Vivi 的历史记录",
            "text": "打卡、抽签和心情都在这里",
            "icon": "📖",
        },
    ]
    return render_template(
        "index.html",
        profile=profile,
        stats=stats,
        latest_checkin=latest_checkin,
        latest_fortune=row_to_fortune(latest_fortune),
        future_letter=future_letter,
        quick_cards=quick_cards,
    )


@app.route("/checkin", methods=["GET", "POST"])
def checkin():
    db = get_db()
    if request.method == "POST":
        mood_key = request.form.get("mood", "")
        note = sanitize_text(request.form.get("note", ""))
        promise = sanitize_text(request.form.get("promise", ""))
        energy_raw = request.form.get("energy", "3")

        if mood_key not in MOODS:
            flash("先选一个今天的心情吧。", "error")
            return redirect(url_for("checkin"))
        if not validate_length(note, 300):
            flash("心情小记最多 300 个字。", "error")
            return redirect(url_for("checkin"))
        if not validate_length(promise, 120):
            flash("给自己的那句话最多 120 个字。", "error")
            return redirect(url_for("checkin"))
        try:
            energy = int(energy_raw)
        except ValueError:
            energy = 3
        energy = max(1, min(5, energy))

        mood = MOODS[mood_key]
        reply = pick_mood_reply(mood_key)
        mini_action = pick_mood_action(mood_key)
        db.execute(
            """
            INSERT INTO checkins (
                mood, mood_label, note, energy, promise, reply, mini_action, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                mood_key,
                mood["label"],
                note,
                energy,
                promise,
                reply,
                mini_action,
                now_iso(),
            ),
        )
        db.commit()
        flash("今天的 Vivi 心情已经被轻轻收好。", "success")
        return redirect(url_for("checkin", saved="1"))

    today_start, today_end = today_range()
    today_latest = db.execute(
        """
        SELECT * FROM checkins
        WHERE created_at >= ? AND created_at < ?
        ORDER BY created_at DESC LIMIT 1
        """,
        (today_start, today_end),
    ).fetchone()
    recent_checkins = db.execute(
        "SELECT * FROM checkins ORDER BY created_at DESC LIMIT 7"
    ).fetchall()
    return render_template(
        "checkin.html",
        moods=MOODS,
        recent_checkins=recent_checkins,
        today_latest=today_latest,
        stats=get_stats(db),
        saved=request.args.get("saved") == "1",
    )


@app.route("/fortune", methods=["GET", "POST"])
def fortune():
    db = get_db()
    if request.method == "POST":
        card = weighted_fortune_choice()
        store_fortune(card)
        flash("今日好运已经被 Vivi 抽到啦。", "success")
        return redirect(url_for("fortune", drawn="1"))

    today_start, today_end = today_range()
    today_card_row = db.execute(
        """
        SELECT * FROM fortune_draws
        WHERE created_at >= ? AND created_at < ?
        ORDER BY created_at DESC LIMIT 1
        """,
        (today_start, today_end),
    ).fetchone()
    history = db.execute(
        "SELECT * FROM fortune_draws ORDER BY created_at DESC LIMIT 5"
    ).fetchall()
    return render_template(
        "fortune.html",
        card=row_to_fortune(today_card_row),
        history=[row_to_fortune(row) for row in history],
        drawn=request.args.get("drawn") == "1",
    )


@app.route("/history")
def history():
    db = get_db()
    checkins = db.execute(
        "SELECT * FROM checkins ORDER BY created_at DESC LIMIT 80"
    ).fetchall()
    fortunes = db.execute(
        "SELECT * FROM fortune_draws ORDER BY created_at DESC LIMIT 50"
    ).fetchall()
    messages = db.execute(
        "SELECT * FROM garden_messages ORDER BY created_at DESC LIMIT 60"
    ).fetchall()
    cola_events = db.execute(
        "SELECT * FROM cola_events ORDER BY created_at DESC LIMIT 60"
    ).fetchall()
    travel_entries = db.execute(
        """
        SELECT e.*, p.title AS plan_title, p.slug AS plan_slug
        FROM travel_entries e
        LEFT JOIN travel_plans p ON p.id = e.plan_id
        ORDER BY e.entry_date DESC, e.created_at DESC LIMIT 60
        """
    ).fetchall()
    return render_template(
        "history.html",
        stats=get_stats(db),
        checkins=checkins,
        fortunes=[row_to_fortune(row) for row in fortunes],
        messages=messages,
        cola_events=cola_events,
        travel_entries=[travel_entry_to_dict(row) for row in travel_entries],
        moods=MOODS,
        garden_tags=GARDEN_TAGS,
    )


@app.route("/cola", methods=["GET", "POST"])
def cola():
    db = get_db()
    latest_response = None
    if request.method == "POST":
        action_key = request.form.get("action", "")
        if action_key not in COLA_ACTIONS:
            flash("可乐没看懂这个互动，再试一次吧。", "error")
            return redirect(url_for("cola"))
        action = COLA_ACTIONS[action_key]
        response = random.choice(action["responses"])
        latest_response = {
            "action": action["label"],
            "emoji": action["emoji"],
            "text": response["text"],
            "rarity": response["rarity"],
        }
        db.execute(
            "INSERT INTO cola_events (action, response, rarity, created_at) "
            "VALUES (?, ?, ?, ?)",
            (action_key, response["text"], response["rarity"], now_iso()),
        )
        db.commit()
        flash("可乐收到了 Vivi 的互动。", "success")

    recent_events = db.execute(
        "SELECT * FROM cola_events ORDER BY created_at DESC LIMIT 8"
    ).fetchall()
    profile = get_daily_profile()
    return render_template(
        "cola.html",
        actions=COLA_ACTIONS,
        counts=get_cola_counts(db),
        status=profile["cola_status"],
        daily_message=profile["cola_message"],
        latest_response=latest_response,
        recent_events=recent_events,
    )


@app.route("/garden", methods=["GET", "POST"])
def garden():
    db = get_db()
    if request.method == "POST":
        tag_key = request.form.get("tag", "")
        content = sanitize_text(request.form.get("content", ""))
        if tag_key not in GARDEN_TAGS:
            flash("先选择一朵花园分类吧。", "error")
            return redirect(url_for("garden"))
        if not content:
            flash("小纸条不能为空。", "error")
            return redirect(url_for("garden"))
        if not validate_length(content, 280):
            flash("花园小纸条最多 280 个字。", "error")
            return redirect(url_for("garden"))
        tag = GARDEN_TAGS[tag_key]
        response = random.choice(tag["responses"])
        db.execute(
            "INSERT INTO garden_messages (tag, content, response, created_at) "
            "VALUES (?, ?, ?, ?)",
            (tag_key, content, response, now_iso()),
        )
        db.commit()
        flash(response, "success")
        return redirect(url_for("garden", tag=tag_key))

    selected_tag = request.args.get("tag", "all")
    if selected_tag != "all" and selected_tag in GARDEN_TAGS:
        messages = db.execute(
            "SELECT * FROM garden_messages WHERE tag = ? ORDER BY created_at DESC LIMIT 36",
            (selected_tag,),
        ).fetchall()
    else:
        selected_tag = "all"
        messages = db.execute(
            "SELECT * FROM garden_messages ORDER BY created_at DESC LIMIT 36"
        ).fetchall()

    bottle_message = None
    if request.args.get("bottle") == "1":
        bottle_message = db.execute(
            "SELECT * FROM garden_messages ORDER BY RANDOM() LIMIT 1"
        ).fetchone()

    return render_template(
        "garden.html",
        tags=GARDEN_TAGS,
        selected_tag=selected_tag,
        messages=messages,
        bottle_message=bottle_message,
    )


@app.route("/travel")
def travel():
    db = get_db()
    plans = get_travel_plan_summaries(db)
    recent_entries = [
        travel_entry_to_dict(row)
        for row in db.execute(
            """
            SELECT e.*, p.title AS plan_title, p.slug AS plan_slug
            FROM travel_entries e
            JOIN travel_plans p ON p.id = e.plan_id
            WHERE p.is_active = 1
            ORDER BY e.entry_date DESC, e.created_at DESC
            LIMIT 8
            """
        ).fetchall()
    ]
    return render_template(
        "travel.html",
        plans=plans,
        recent_entries=recent_entries,
        surprises=get_active_surprises("travel"),
    )


@app.route("/travel/<slug>", methods=["GET", "POST"])
def travel_plan(slug):
    db = get_db()
    plan = get_travel_plan_by_slug(slug)
    if not plan:
        abort(404)

    if request.method == "POST":
        action = request.form.get("action", "entry")
        if action == "postcard":
            postcard = generate_travel_postcard(sanitize_text(request.form.get("postcard_location", "")))
            db.execute(
                "INSERT INTO travel_postcards (plan_id, title, location, content, cola_comment, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    plan["id"],
                    postcard["title"],
                    postcard["location"],
                    postcard["content"],
                    postcard["cola_comment"],
                    now_iso(),
                ),
            )
            db.commit()
            flash("今日旅行明信片已经生成。", "success")
            return redirect(url_for("travel_plan", slug=plan["slug"], postcard="1"))

        entry_date = sanitize_text(request.form.get("entry_date", "")) or today_vancouver().isoformat()
        location = sanitize_text(request.form.get("location", ""))
        mood_key = request.form.get("mood", "")
        weather = sanitize_text(request.form.get("weather", ""))
        content = sanitize_text(request.form.get("content", ""))
        highlight = sanitize_text(request.form.get("highlight", ""))
        difficulty = sanitize_text(request.form.get("difficulty", ""))
        remember_text = sanitize_text(request.form.get("remember_text", ""))
        tags = request.form.getlist("tags")
        try:
            energy = int(request.form.get("energy", "3"))
        except ValueError:
            energy = 3
        energy = max(1, min(5, energy))

        if mood_key not in TRAVEL_MOODS:
            flash("先选择一个旅行心情吧。", "error")
            return redirect(url_for("travel_plan", slug=plan["slug"]))
        if not location:
            flash("写一个今天的大概地点吧，不需要太具体。", "error")
            return redirect(url_for("travel_plan", slug=plan["slug"]))
        if not content:
            flash("旅行手帐正文不能为空。", "error")
            return redirect(url_for("travel_plan", slug=plan["slug"]))
        if not validate_travel_lengths(content, highlight, difficulty, remember_text):
            flash("文字有一点太长啦，帮 Vivi 轻轻缩短一点。", "error")
            return redirect(url_for("travel_plan", slug=plan["slug"]))

        safe_tags = [tag for tag in tags if tag in TRAVEL_TAGS]
        mood = TRAVEL_MOODS[mood_key]
        cola_reply = generate_travel_cola_reply(mood_key, safe_tags)
        timestamp = now_iso()
        db.execute(
            """
            INSERT INTO travel_entries (
                plan_id, entry_date, location, mood, mood_label, weather, energy, tags,
                content, highlight, difficulty, remember_text, cola_reply,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                plan["id"],
                entry_date,
                location,
                mood_key,
                mood["label"],
                weather,
                energy,
                encode_tags(safe_tags),
                content,
                highlight,
                difficulty,
                remember_text,
                cola_reply,
                timestamp,
                timestamp,
            ),
        )
        db.commit()
        flash("旅行手帐已经收好，可乐远程盖了一个爪爪章。", "success")
        return redirect(url_for("travel_plan", slug=plan["slug"], saved="1"))

    route_cards = db.execute(
        """
        SELECT * FROM itinerary_route_cards
        WHERE is_active = 1 AND plan_id = ?
        ORDER BY sort_order, id
        """,
        (plan["id"],),
    ).fetchall()
    entries = [
        travel_entry_to_dict(row)
        for row in db.execute(
            """
            SELECT * FROM travel_entries
            WHERE plan_id = ?
            ORDER BY entry_date DESC, created_at DESC LIMIT 18
            """,
            (plan["id"],),
        ).fetchall()
    ]
    bottle_entry = None
    bottle_postcard = None
    if request.args.get("bottle") == "1":
        row = db.execute(
            "SELECT * FROM travel_entries WHERE plan_id = ? ORDER BY RANDOM() LIMIT 1",
            (plan["id"],),
        ).fetchone()
        if row:
            bottle_entry = travel_entry_to_dict(row)
        else:
            bottle_postcard = {
                "title": "一张还没寄出的旅行明信片",
                "content": random.choice(TRAVEL_POSTCARDS),
                "cola_comment": random.choice(COLA_TRAVEL_COMMENTS),
            }
    latest_postcard = None
    if request.args.get("postcard") == "1":
        latest_postcard = db.execute(
            "SELECT * FROM travel_postcards WHERE plan_id = ? ORDER BY created_at DESC LIMIT 1",
            (plan["id"],),
        ).fetchone()

    profile = get_daily_profile()
    seed = profile["seed"]
    return render_template(
        "travel_plan.html",
        plan=plan,
        entries=entries,
        route_cards=route_cards,
        travel_tags=TRAVEL_TAGS,
        travel_moods=TRAVEL_MOODS,
        daily_prompt=random_choice_by_seed(TRAVEL_PROMPTS, seed, 1),
        prompt_pool=TRAVEL_PROMPTS,
        safety_reminder=random_choice_by_seed(TRAVEL_SAFETY_REMINDERS, seed, 2),
        route_message=random_choice_by_seed(ROUTE_GENTLE_MESSAGES, seed, 3),
        brave_praise=random_choice_by_seed(TRAVEL_BRAVE_PRAISE, seed, 4),
        postcard_seed=random_choice_by_seed(TRAVEL_POSTCARDS, seed, 5),
        bottle_entry=bottle_entry,
        bottle_postcard=bottle_postcard,
        latest_postcard=latest_postcard,
        surprises=get_active_surprises("travel"),
    )


@app.route("/box")
def box():
    db = get_db()
    profile = get_daily_profile()
    seed = profile["seed"]
    daily_box = {
        "praise": random_choice_by_seed(PRAISE_SENTENCES, seed, 1),
        "task": random_choice_by_seed(MINI_TASKS, seed, 2),
        "healing": random_choice_by_seed(HEALING_SENTENCES, seed, 3),
        "reward": random_choice_by_seed(REWARDS, seed, 4),
        "certificate": random_choice_by_seed(BOX_CERTIFICATES, seed, 5),
        "outdoor": random_choice_by_seed(OUTDOOR_ADVENTURES, seed, 6),
        "cloud": random_choice_by_seed(CLOUD_OBSERVATIONS, seed, 7),
        "walk": random_choice_by_seed(WALK_REASONS, seed, 8),
        "milktea": random_choice_by_seed(MILK_TEA_COUPONS, seed, 9),
        "cola_spell": random_choice_by_seed(COLA_GUARDIAN_SPELLS, seed, 10),
        "sticker": random_choice_by_seed(GOOD_LUCK_STICKERS, seed, 11),
    }
    for kind in ("praise", "healing", "reward"):
        remember_box_event(db, kind, daily_box[kind])
    db.commit()
    recent_box_events = db.execute(
        "SELECT * FROM box_events ORDER BY created_at DESC LIMIT 9"
    ).fetchall()
    return render_template(
        "box.html",
        daily_box=daily_box,
        praise_sentences=PRAISE_SENTENCES,
        healing_sentences=HEALING_SENTENCES,
        mini_tasks=MINI_TASKS,
        rewards=REWARDS,
        outdoor_adventures=OUTDOOR_ADVENTURES,
        cloud_observations=CLOUD_OBSERVATIONS,
        walk_reasons=WALK_REASONS,
        milk_tea_coupons=MILK_TEA_COUPONS,
        cola_guardian_spells=COLA_GUARDIAN_SPELLS,
        good_luck_stickers=GOOD_LUCK_STICKERS,
        heart_messages=BOX_HEART_MESSAGES,
        recent_box_events=recent_box_events,
        surprises=get_active_surprises("box"),
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    admin_password = get_admin_password()
    if request.method == "POST":
        if not admin_password:
            flash("生产环境缺少 ADMIN_PASSWORD，后台登录已关闭。", "error")
            return redirect(url_for("admin_login"))
        password = request.form.get("password", "")
        if password == admin_password:
            session["admin_logged_in"] = True
            flash("欢迎回来，小后台已打开。", "success")
            return redirect(url_for("admin"))
        flash("密码不对，再轻轻试一次。", "error")
    return render_template(
        "admin.html",
        mode="login",
        fallback_enabled=admin_password == ADMIN_FALLBACK_PASSWORD,
    )


@app.route("/admin/logout", methods=["POST"])
@require_admin
def admin_logout():
    session.clear()
    flash("已经退出小后台。", "success")
    return redirect(url_for("index"))


@app.route("/admin")
@require_admin
def admin():
    db = get_db()
    checkins = db.execute(
        "SELECT * FROM checkins ORDER BY created_at DESC LIMIT 50"
    ).fetchall()
    messages = db.execute(
        "SELECT * FROM garden_messages ORDER BY created_at DESC LIMIT 50"
    ).fetchall()
    fortunes = db.execute(
        "SELECT * FROM fortune_draws ORDER BY created_at DESC LIMIT 50"
    ).fetchall()
    cola_events = db.execute(
        "SELECT * FROM cola_events ORDER BY created_at DESC LIMIT 50"
    ).fetchall()
    return render_template(
        "admin.html",
        mode="dashboard",
        stats=get_stats(db),
        checkins=checkins,
        messages=messages,
        fortunes=fortunes,
        cola_events=cola_events,
        tags=GARDEN_TAGS,
        cola_actions=COLA_ACTIONS,
    )


@app.route("/admin/delete/checkin/<int:item_id>", methods=["POST"])
@require_admin
def delete_checkin(item_id):
    get_db().execute("DELETE FROM checkins WHERE id = ?", (item_id,))
    get_db().commit()
    flash("打卡记录已删除。", "success")
    return redirect(url_for("admin"))


@app.route("/admin/delete/message/<int:item_id>", methods=["POST"])
@require_admin
def delete_message(item_id):
    get_db().execute("DELETE FROM garden_messages WHERE id = ?", (item_id,))
    get_db().commit()
    flash("花园纸条已删除。", "success")
    return redirect(url_for("admin"))


@app.route("/admin/delete/fortune/<int:item_id>", methods=["POST"])
@require_admin
def delete_fortune(item_id):
    get_db().execute("DELETE FROM fortune_draws WHERE id = ?", (item_id,))
    get_db().commit()
    flash("抽签记录已删除。", "success")
    return redirect(url_for("admin"))


@app.route("/admin/delete/cola/<int:item_id>", methods=["POST"])
@require_admin
def delete_cola(item_id):
    get_db().execute("DELETE FROM cola_events WHERE id = ?", (item_id,))
    get_db().commit()
    flash("可乐互动已删除。", "success")
    return redirect(url_for("admin"))


@app.route("/admin/export")
@require_admin
def admin_export():
    db = get_db()
    payload = {
        "exported_at": now_iso(),
        "stats": get_stats(db),
        "checkins": rows_as_dicts(
            db.execute("SELECT * FROM checkins ORDER BY created_at DESC").fetchall()
        ),
        "garden_messages": rows_as_dicts(
            db.execute(
                "SELECT * FROM garden_messages ORDER BY created_at DESC"
            ).fetchall()
        ),
        "fortune_draws": rows_as_dicts(
            db.execute("SELECT * FROM fortune_draws ORDER BY created_at DESC").fetchall()
        ),
        "cola_events": rows_as_dicts(
            db.execute("SELECT * FROM cola_events ORDER BY created_at DESC").fetchall()
        ),
        "box_events": rows_as_dicts(
            db.execute("SELECT * FROM box_events ORDER BY created_at DESC").fetchall()
        ),
    }
    return Response(
        json.dumps(payload, ensure_ascii=False, indent=2),
        mimetype="application/json; charset=utf-8",
        headers={
            "Content-Disposition": "attachment; filename=forvivi-export.json",
        },
    )


@app.route("/owner/login", methods=["GET", "POST"])
def owner_login():
    username, password, fallback_enabled = get_owner_credentials()
    if request.method == "POST":
        if not password:
            flash("生产环境缺少 OWNER_PASSWORD，Guan 控制台登录已关闭。", "error")
            return redirect(url_for("owner_login"))
        submitted_username = request.form.get("username", "")
        submitted_password = request.form.get("password", "")
        if hmac.compare_digest(submitted_username, username) and hmac.compare_digest(
            submitted_password, password
        ):
            session["owner_logged_in"] = True
            flash("Guan 的私密控制台已打开。", "success")
            return redirect(url_for("owner_dashboard"))
        flash("控制台暗号不对，再试一次。", "error")
    return render_template("owner_login.html", fallback_enabled=fallback_enabled)


@app.route("/owner/logout", methods=["GET", "POST"])
@require_owner
def owner_logout():
    session.pop("owner_logged_in", None)
    flash("Guan 控制台已退出。", "success")
    return redirect(url_for("owner_login"))


@app.route("/owner/dashboard")
@require_owner
def owner_dashboard():
    db = get_db()
    travel_plans = get_travel_plan_summaries(db, include_inactive=True)
    filters = {
        "plan_id": sanitize_text(request.args.get("plan_id", "")),
        "date": sanitize_text(request.args.get("date", "")),
        "location": sanitize_text(request.args.get("location", "")),
        "tag": sanitize_text(request.args.get("tag", "")),
        "mood": sanitize_text(request.args.get("mood", "")),
    }
    clauses = []
    params = []
    selected_plan_id = ""
    if filters["plan_id"]:
        try:
            selected_plan_id = str(int(filters["plan_id"]))
        except ValueError:
            selected_plan_id = ""
    if selected_plan_id:
        clauses.append("e.plan_id = ?")
        params.append(selected_plan_id)
    if filters["date"]:
        clauses.append("e.entry_date = ?")
        params.append(filters["date"])
    if filters["location"]:
        clauses.append("e.location LIKE ?")
        params.append(f"%{filters['location']}%")
    if filters["tag"] in TRAVEL_TAGS:
        clauses.append("e.tags LIKE ?")
        params.append(f"%{filters['tag']}%")
    if filters["mood"] in TRAVEL_MOODS:
        clauses.append("e.mood = ?")
        params.append(filters["mood"])
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    travel_rows = db.execute(
        f"""
        SELECT e.*, p.title AS plan_title, p.slug AS plan_slug
        FROM travel_entries e
        LEFT JOIN travel_plans p ON p.id = e.plan_id
        {where}
        ORDER BY e.entry_date DESC, e.created_at DESC LIMIT 120
        """,
        params,
    ).fetchall()

    return render_template(
        "owner_dashboard.html",
        stats=get_owner_stats(db),
        filters=filters,
        travel_plans=travel_plans,
        selected_plan_id=selected_plan_id,
        travel_entries=[travel_entry_to_dict(row) for row in travel_rows],
        travel_tags=TRAVEL_TAGS,
        travel_moods=TRAVEL_MOODS,
        recent_checkins=db.execute("SELECT * FROM checkins ORDER BY created_at DESC LIMIT 8").fetchall(),
        recent_messages=db.execute("SELECT * FROM garden_messages ORDER BY created_at DESC LIMIT 8").fetchall(),
        recent_fortunes=db.execute("SELECT * FROM fortune_draws ORDER BY created_at DESC LIMIT 8").fetchall(),
        recent_cola=db.execute("SELECT * FROM cola_events ORDER BY created_at DESC LIMIT 8").fetchall(),
        recent_travel=[travel_entry_to_dict(row) for row in db.execute(
            """
            SELECT e.*, p.title AS plan_title, p.slug AS plan_slug
            FROM travel_entries e
            LEFT JOIN travel_plans p ON p.id = e.plan_id
            ORDER BY e.created_at DESC LIMIT 8
            """
        ).fetchall()],
        route_cards=db.execute(
            """
            SELECT r.*, p.title AS plan_title
            FROM itinerary_route_cards r
            LEFT JOIN travel_plans p ON p.id = r.plan_id
            ORDER BY r.sort_order, r.id
            """
        ).fetchall(),
        private_notes=db.execute("SELECT * FROM owner_private_notes ORDER BY created_at DESC LIMIT 20").fetchall(),
        surprises=db.execute("SELECT * FROM surprise_messages ORDER BY created_at DESC LIMIT 30").fetchall(),
    )


@app.route("/owner/travel-plan/add", methods=["POST"])
@require_owner
def owner_add_travel_plan():
    db = get_db()
    title = sanitize_text(request.form.get("title", "")) or "新的旅行计划"
    slug = unique_travel_slug(db, request.form.get("slug") or title)
    timestamp = now_iso()
    db.execute(
        """
        INSERT INTO travel_plans (
            slug, title, subtitle, date_range, destination, emoji, status,
            cover_note, is_active, sort_order, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            slug,
            title,
            sanitize_text(request.form.get("subtitle", "")),
            sanitize_text(request.form.get("date_range", "")),
            sanitize_text(request.form.get("destination", "")),
            sanitize_text(request.form.get("emoji", "")) or "🧳",
            sanitize_text(request.form.get("status", "")) or "planned",
            sanitize_text(request.form.get("cover_note", "")),
            1 if request.form.get("is_active") else 0,
            int(request.form.get("sort_order", "100") or 100),
            timestamp,
            timestamp,
        ),
    )
    db.commit()
    flash("新的旅行计划已创建。", "success")
    return redirect(url_for("owner_dashboard"))


@app.route("/owner/travel-plan/update/<int:item_id>", methods=["POST"])
@require_owner
def owner_update_travel_plan(item_id):
    db = get_db()
    existing = db.execute("SELECT * FROM travel_plans WHERE id = ?", (item_id,)).fetchone()
    if not existing:
        abort(404)
    title = sanitize_text(request.form.get("title", "")) or "旅行计划"
    raw_slug = sanitize_text(request.form.get("slug", "")) or existing["slug"] or title
    slug = unique_travel_slug(db, raw_slug, existing_id=item_id)
    db.execute(
        """
        UPDATE travel_plans
        SET slug = ?, title = ?, subtitle = ?, date_range = ?, destination = ?,
            emoji = ?, status = ?, cover_note = ?, is_active = ?, sort_order = ?,
            updated_at = ?
        WHERE id = ?
        """,
        (
            slug,
            title,
            sanitize_text(request.form.get("subtitle", "")),
            sanitize_text(request.form.get("date_range", "")),
            sanitize_text(request.form.get("destination", "")),
            sanitize_text(request.form.get("emoji", "")) or "🧳",
            sanitize_text(request.form.get("status", "")) or "planned",
            sanitize_text(request.form.get("cover_note", "")),
            1 if request.form.get("is_active") else 0,
            int(request.form.get("sort_order", "100") or 100),
            now_iso(),
            item_id,
        ),
    )
    db.commit()
    flash("旅行计划已更新。", "success")
    return redirect(url_for("owner_dashboard", plan_id=item_id))


@app.route("/owner/delete/travel/<int:item_id>", methods=["POST"])
@require_owner
def owner_delete_travel(item_id):
    get_db().execute("DELETE FROM travel_entries WHERE id = ?", (item_id,))
    get_db().commit()
    flash("旅行手帐条目已删除。", "success")
    return redirect(url_for("owner_dashboard"))


@app.route("/owner/route/add", methods=["POST"])
@require_owner
def owner_add_route():
    db = get_db()
    plan_id = coerce_plan_id(db, request.form.get("plan_id"))
    timestamp = now_iso()
    db.execute(
        """
        INSERT INTO itinerary_route_cards (
            plan_id, date_range, title, location, emoji, vibe, tiny_note, prompt,
            private_note, surprise_idea, sort_order, is_active, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            plan_id,
            sanitize_text(request.form.get("date_range", "")),
            sanitize_text(request.form.get("title", "")) or "新的路线卡片",
            sanitize_text(request.form.get("location", "")),
            sanitize_text(request.form.get("emoji", "")) or "📍",
            sanitize_text(request.form.get("vibe", "")),
            sanitize_text(request.form.get("tiny_note", "")),
            sanitize_text(request.form.get("prompt", "")),
            sanitize_text(request.form.get("private_note", "")),
            sanitize_text(request.form.get("surprise_idea", "")),
            int(request.form.get("sort_order", "100") or 100),
            1 if request.form.get("is_active") else 0,
            timestamp,
            timestamp,
        ),
    )
    db.commit()
    flash("路线卡片已新增。", "success")
    return redirect(url_for("owner_dashboard", plan_id=plan_id))


@app.route("/owner/route/update/<int:item_id>", methods=["POST"])
@require_owner
def owner_update_route(item_id):
    db = get_db()
    plan_id = coerce_plan_id(db, request.form.get("plan_id"))
    db.execute(
        """
        UPDATE itinerary_route_cards
        SET plan_id = ?, date_range = ?, title = ?, location = ?, emoji = ?, vibe = ?,
            tiny_note = ?, prompt = ?, private_note = ?, surprise_idea = ?,
            sort_order = ?, is_active = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            plan_id,
            sanitize_text(request.form.get("date_range", "")),
            sanitize_text(request.form.get("title", "")) or "路线卡片",
            sanitize_text(request.form.get("location", "")),
            sanitize_text(request.form.get("emoji", "")) or "📍",
            sanitize_text(request.form.get("vibe", "")),
            sanitize_text(request.form.get("tiny_note", "")),
            sanitize_text(request.form.get("prompt", "")),
            sanitize_text(request.form.get("private_note", "")),
            sanitize_text(request.form.get("surprise_idea", "")),
            int(request.form.get("sort_order", "100") or 100),
            1 if request.form.get("is_active") else 0,
            now_iso(),
            item_id,
        ),
    )
    db.commit()
    flash("路线卡片已更新。", "success")
    return redirect(url_for("owner_dashboard", plan_id=plan_id))


@app.route("/owner/route/delete/<int:item_id>", methods=["POST"])
@require_owner
def owner_delete_route(item_id):
    get_db().execute("DELETE FROM itinerary_route_cards WHERE id = ?", (item_id,))
    get_db().commit()
    flash("路线卡片已删除。", "success")
    return redirect(url_for("owner_dashboard"))


@app.route("/owner/private-note/add", methods=["POST"])
@require_owner
def owner_add_private_note():
    get_db().execute(
        "INSERT INTO owner_private_notes (title, content, created_at) VALUES (?, ?, ?)",
        (
            sanitize_text(request.form.get("title", "")) or "Guan 的私密备忘",
            sanitize_text(request.form.get("content", "")),
            now_iso(),
        ),
    )
    get_db().commit()
    flash("私密备忘已保存，只在 Guan 控制台可见。", "success")
    return redirect(url_for("owner_dashboard"))


@app.route("/owner/private-note/delete/<int:item_id>", methods=["POST"])
@require_owner
def owner_delete_private_note(item_id):
    get_db().execute("DELETE FROM owner_private_notes WHERE id = ?", (item_id,))
    get_db().commit()
    flash("私密备忘已删除。", "success")
    return redirect(url_for("owner_dashboard"))


@app.route("/owner/surprise/add", methods=["POST"])
@require_owner
def owner_add_surprise():
    timestamp = now_iso()
    get_db().execute(
        """
        INSERT INTO surprise_messages (
            title, content, unlock_date, target_page, is_active, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            sanitize_text(request.form.get("title", "")) or "一个小惊喜",
            sanitize_text(request.form.get("content", "")),
            sanitize_text(request.form.get("unlock_date", "")),
            sanitize_text(request.form.get("target_page", "travel")) or "travel",
            1 if request.form.get("is_active") else 0,
            timestamp,
            timestamp,
        ),
    )
    get_db().commit()
    flash("隐藏惊喜已保存。", "success")
    return redirect(url_for("owner_dashboard"))


@app.route("/owner/surprise/update/<int:item_id>", methods=["POST"])
@require_owner
def owner_update_surprise(item_id):
    get_db().execute(
        """
        UPDATE surprise_messages
        SET title = ?, content = ?, unlock_date = ?, target_page = ?,
            is_active = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            sanitize_text(request.form.get("title", "")) or "一个小惊喜",
            sanitize_text(request.form.get("content", "")),
            sanitize_text(request.form.get("unlock_date", "")),
            sanitize_text(request.form.get("target_page", "travel")) or "travel",
            1 if request.form.get("is_active") else 0,
            now_iso(),
            item_id,
        ),
    )
    get_db().commit()
    flash("隐藏惊喜已更新。", "success")
    return redirect(url_for("owner_dashboard"))


@app.route("/owner/surprise/delete/<int:item_id>", methods=["POST"])
@require_owner
def owner_delete_surprise(item_id):
    get_db().execute("DELETE FROM surprise_messages WHERE id = ?", (item_id,))
    get_db().commit()
    flash("隐藏惊喜已删除。", "success")
    return redirect(url_for("owner_dashboard"))


@app.route("/owner/export/all")
@require_owner
def owner_export_all():
    return json_download(build_export_payload(include_private=True), "forvivi-owner-export.json")


@app.route("/owner/export/travel")
@require_owner
def owner_export_travel():
    db = get_db()
    payload = {
        "exported_at": now_iso(),
        "travel_plans": rows_as_dicts(db.execute("SELECT * FROM travel_plans ORDER BY sort_order, id").fetchall()),
        "travel_entries": rows_as_dicts(db.execute("SELECT * FROM travel_entries ORDER BY entry_date DESC, created_at DESC").fetchall()),
        "travel_postcards": rows_as_dicts(db.execute("SELECT * FROM travel_postcards ORDER BY created_at DESC").fetchall()),
        "route_cards": rows_as_dicts(db.execute("SELECT * FROM itinerary_route_cards ORDER BY sort_order, id").fetchall()),
    }
    return json_download(payload, "forvivi-travel-export.json")


@app.route("/owner/export/messages")
@require_owner
def owner_export_messages():
    db = get_db()
    payload = {
        "exported_at": now_iso(),
        "checkins": rows_as_dicts(db.execute("SELECT * FROM checkins ORDER BY created_at DESC").fetchall()),
        "garden_messages": rows_as_dicts(db.execute("SELECT * FROM garden_messages ORDER BY created_at DESC").fetchall()),
        "travel_entries": rows_as_dicts(db.execute("SELECT * FROM travel_entries ORDER BY entry_date DESC, created_at DESC").fetchall()),
    }
    return json_download(payload, "forvivi-messages-export.json")


with app.app_context():
    init_db()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)

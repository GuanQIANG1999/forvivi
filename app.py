import json
import hmac
import os
import random
import re
import sqlite3
from datetime import date, datetime, time, timedelta
from functools import wraps
from pathlib import Path

from flask import (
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
    WALK_REASONS,
)

BASE_DIR = Path(__file__).resolve().parent
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
ADMIN_FALLBACK_PASSWORD = "forvivi-local-admin"
VIVI_FALLBACK_USERNAME = "vivichen"
VIVI_FALLBACK_PASSWORD = "vivi_guan"
PROTECTED_ENDPOINTS = {"index", "checkin", "fortune", "cola", "garden", "box"}

app = Flask(__name__, instance_relative_config=True)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-forvivi-change-this-secret"),
    DATABASE=str(Path(app.instance_path) / "forvivi.sqlite3"),
)
Path(app.instance_path).mkdir(parents=True, exist_ok=True)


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
        """
    )
    _ensure_column(db, "checkins", "energy", "INTEGER NOT NULL DEFAULT 3")
    _ensure_column(db, "checkins", "promise", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "checkins", "reply", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "checkins", "mini_action", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "garden_messages", "response", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "cola_events", "response", "TEXT NOT NULL DEFAULT ''")
    _ensure_column(db, "cola_events", "rarity", "TEXT NOT NULL DEFAULT 'normal'")
    db.commit()


def now_iso():
    return datetime.now().replace(microsecond=0).isoformat()


def today_range():
    start = datetime.combine(date.today(), time.min)
    end = start + timedelta(days=1)
    return start.isoformat(), end.isoformat()


def get_daily_seed(day=None):
    day_key = (day or date.today()).isoformat()
    return sum((index + 1) * ord(char) for index, char in enumerate(day_key))


def random_choice_by_seed(items, seed, salt=0):
    if not items:
        return None
    return items[(seed + salt * 97) % len(items)]


def get_time_greeting():
    hour = datetime.now().hour
    if 5 <= hour < 11:
        return "早安 Vivi，今天也要被温柔对待"
    if 11 <= hour < 17:
        return "午安 Vivi，记得好好吃饭"
    if 17 <= hour < 23:
        return "晚上好 Vivi，今天辛苦啦"
    return "夜深啦，Vivi 可以慢慢放松一下"


def get_daily_profile(day=None):
    current_day = day or date.today()
    seed = get_daily_seed(current_day)
    warmth = 55 + (seed % 46)
    hour = datetime.now().hour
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
    today = date.today()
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


def is_production_like():
    return bool(
        os.environ.get("RENDER")
        or os.environ.get("RAILWAY_ENVIRONMENT")
        or os.environ.get("PORT")
        or os.environ.get("APP_ENV", "").lower() == "production"
    )


def get_admin_password():
    configured = os.environ.get("ADMIN_PASSWORD")
    if configured:
        return configured
    if is_production_like():
        return None
    return ADMIN_FALLBACK_PASSWORD


def get_vivi_credentials():
    return (
        os.environ.get("VIVI_USERNAME", VIVI_FALLBACK_USERNAME),
        os.environ.get("VIVI_PASSWORD", VIVI_FALLBACK_PASSWORD),
    )


def safe_next_url(value):
    if value and value.startswith("/") and not value.startswith("//"):
        return value
    return url_for("index")


@app.before_request
def require_vivi_login():
    if request.endpoint in PROTECTED_ENDPOINTS and not session.get("vivi_logged_in"):
        return redirect(url_for("login", next=request.full_path.rstrip("?")))
    return None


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
        {"endpoint": "box", "label": "小盒子", "icon": "▣"},
    ]
    return {
        "nav_items": nav_items,
        "admin_logged_in": session.get("admin_logged_in", False),
        "vivi_logged_in": session.get("vivi_logged_in", False),
        "rarity_meta": RARITY_META,
        "current_year": datetime.now().year,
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
        expected_username, expected_password = get_vivi_credentials()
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
            "endpoint": "box",
            "title": "Vivi 的小盒子",
            "text": "夸夸、奖励和摆烂许可",
            "icon": "🎁",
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


with app.app_context():
    init_db()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)

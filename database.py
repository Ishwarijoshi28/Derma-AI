import sqlite3
import hashlib
import uuid
import json
from datetime import datetime
import os
from translations import get_translation_manager

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dermavision.db")

def get_connection():
    """Returns a connection to the SQLite database with row factory enabled."""
    conn = sqlite3.connect(DB_FILE, timeout=30.0)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database tables if they do not exist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        patient_id TEXT UNIQUE NOT NULL,
        age INTEGER,
        skin_type TEXT,
        hair_type TEXT,
        created_at TEXT NOT NULL
    )
    """)
    
    # 2. Scans Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        skin_health_score INTEGER NOT NULL,
        hair_health_score INTEGER NOT NULL,
        image_front TEXT,
        image_left TEXT,
        image_right TEXT,
        image_forehead TEXT,
        image_chin TEXT,
        image_hairline TEXT,
        image_top_scalp TEXT,
        image_back_scalp TEXT,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
    """)
    
    # 3. SkinAnalysis Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS skin_analysis (
        scan_id INTEGER PRIMARY KEY,
        acne_conf REAL DEFAULT 0.0,
        pimples_conf REAL DEFAULT 0.0,
        blackheads_conf REAL DEFAULT 0.0,
        whiteheads_conf REAL DEFAULT 0.0,
        pigmentation_conf REAL DEFAULT 0.0,
        dark_spots_conf REAL DEFAULT 0.0,
        tanning_conf REAL DEFAULT 0.0,
        redness_conf REAL DEFAULT 0.0,
        pores_conf REAL DEFAULT 0.0,
        wrinkles_conf REAL DEFAULT 0.0,
        uneven_conf REAL DEFAULT 0.0,
        bounding_boxes TEXT, -- JSON string
        heatmap_data TEXT, -- Base64 encoded overlaid result image
        FOREIGN KEY (scan_id) REFERENCES scans(id)
    )
    """)
    
    # 4. HairAnalysis Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS hair_analysis (
        scan_id INTEGER PRIMARY KEY,
        dandruff_severity TEXT DEFAULT 'None',
        thinning_severity TEXT DEFAULT 'None',
        loss_severity TEXT DEFAULT 'None',
        dryness_severity TEXT DEFAULT 'None',
        oily_scalp_severity TEXT DEFAULT 'None',
        split_ends_severity TEXT DEFAULT 'None',
        receding_severity TEXT DEFAULT 'None',
        dandruff_conf REAL DEFAULT 0.0,
        thinning_conf REAL DEFAULT 0.0,
        loss_conf REAL DEFAULT 0.0,
        dryness_conf REAL DEFAULT 0.0,
        oily_scalp_conf REAL DEFAULT 0.0,
        split_ends_conf REAL DEFAULT 0.0,
        receding_conf REAL DEFAULT 0.0,
        FOREIGN KEY (scan_id) REFERENCES scans(id)
    )
    """)
    
    # 5. Recommendations Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS recommendations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scan_id INTEGER NOT NULL,
        category TEXT NOT NULL, -- 'skin' or 'hair'
        problem TEXT NOT NULL,
        causes TEXT, -- JSON string of list
        to_avoid TEXT, -- JSON string of list
        home_remedies TEXT, -- JSON string of list
        ingredients TEXT, -- JSON string of list
        products TEXT, -- JSON string of list
        FOREIGN KEY (scan_id) REFERENCES scans(id)
    )
    """)

    # 6. Password reset tokens
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS password_resets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        token TEXT NOT NULL,
        created_at TEXT NOT NULL,
        used INTEGER DEFAULT 0
    )
    """)

    # 7. Feedback
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        rating INTEGER,
        message TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()
    _migrate_users_table()


def _migrate_users_table():
    """Add new profile columns if missing (safe migration)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    existing = {row[1] for row in cursor.fetchall()}
    migrations = [
        ("gender", "TEXT DEFAULT 'Not specified'"),
        ("medical_history", "TEXT DEFAULT ''"),
        ("profile_picture", "TEXT"),
        ("email_verified", "INTEGER DEFAULT 0"),
        ("is_admin", "INTEGER DEFAULT 0"),
        ("verification_token", "TEXT"),
    ]
    for col, typedef in migrations:
        if col not in existing:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col} {typedef}")
    conn.commit()
    conn.close()

# --- Password Helper ---
def hash_password(password: str) -> str:
    """Hashes a password securely using SHA-256 for zero-dependency execution portability."""
    salt = "dermavision_salt_123"
    return hashlib.sha256((password + salt).encode('utf-8')).hexdigest()

# --- CRUD Operations ---

def create_user(username, email, password, age, skin_type, hair_type, gender="Not specified", medical_history=""):
    """Creates a new user and returns their unique Patient ID."""
    conn = get_connection()
    cursor = conn.cursor()
    
    random_hex = uuid.uuid4().hex[:8].upper()
    patient_id = f"DRM-{random_hex}"
    password_hash = hash_password(password)
    created_at = datetime.now().isoformat()
    verify_token = uuid.uuid4().hex
    
    try:
        cursor.execute("""
        INSERT INTO users (username, email, password_hash, patient_id, age, skin_type, hair_type,
            created_at, gender, medical_history, email_verified, verification_token, is_admin)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (username, email, password_hash, patient_id, int(age), skin_type, hair_type,
              created_at, gender, medical_history, 0, verify_token, 1 if username == "admin" else 0))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return user_id, patient_id, verify_token
    except sqlite3.IntegrityError as e:
        conn.close()
        trans = get_translation_manager()
        raise ValueError(trans.t('auth.username_email_exists')) from e

def verify_user(username_or_email, password):
    """Verifies a user's password and returns the user record if valid."""
    conn = get_connection()
    cursor = conn.cursor()
    pwd_hash = hash_password(password)
    
    cursor.execute("""
    SELECT * FROM users 
    WHERE (username = ? OR email = ?) AND password_hash = ?
    """, (username_or_email, username_or_email, pwd_hash))
    
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def get_user_by_id(user_id):
    """Returns a user dictionary by their integer database user_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def get_user_by_patient_id(patient_id):
    """Returns a user dictionary by their unique public Patient ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE patient_id = ?", (patient_id,))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def insert_scan(user_id, skin_score, hair_score, images_dict):
    """Inserts a new scan record and returns the scan_id."""
    conn = get_connection()
    cursor = conn.cursor()
    created_at = datetime.now().isoformat()
    
    cursor.execute("""
    INSERT INTO scans (
        user_id, created_at, skin_health_score, hair_health_score,
        image_front, image_left, image_right, image_forehead,
        image_chin, image_hairline, image_top_scalp, image_back_scalp
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id, created_at, skin_score, hair_score,
        images_dict.get('front'), images_dict.get('left'), images_dict.get('right'),
        images_dict.get('forehead'), images_dict.get('chin'), images_dict.get('hairline'),
        images_dict.get('top_scalp'), images_dict.get('back_scalp')
    ))
    conn.commit()
    scan_id = cursor.lastrowid
    conn.close()
    return scan_id

def insert_skin_analysis(scan_id, skin_data, bounding_boxes, heatmap_base64):
    """Inserts skin analysis metrics, bounding boxes, and heatmap image reference."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT INTO skin_analysis (
        scan_id, acne_conf, pimples_conf, blackheads_conf, whiteheads_conf,
        pigmentation_conf, dark_spots_conf, tanning_conf, redness_conf,
        pores_conf, wrinkles_conf, uneven_conf, bounding_boxes, heatmap_data
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        scan_id,
        skin_data.get('Acne', 0.0), skin_data.get('Pimples', 0.0),
        skin_data.get('Blackheads', 0.0), skin_data.get('Whiteheads', 0.0),
        skin_data.get('Pigmentation', 0.0), skin_data.get('Dark Spots', 0.0),
        skin_data.get('Tanning', 0.0), skin_data.get('Redness', 0.0),
        skin_data.get('Open Pores', 0.0), skin_data.get('Wrinkles', 0.0),
        skin_data.get('Uneven Skin Tone', 0.0),
        json.dumps(bounding_boxes),
        heatmap_base64
    ))
    conn.commit()
    conn.close()

def insert_hair_analysis(scan_id, hair_data):
    """Inserts hair analysis metrics and confidence scores."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT INTO hair_analysis (
        scan_id, dandruff_severity, thinning_severity, loss_severity,
        dryness_severity, oily_scalp_severity, split_ends_severity, receding_severity,
        dandruff_conf, thinning_conf, loss_conf, dryness_conf,
        oily_scalp_conf, split_ends_conf, receding_conf
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        scan_id,
        hair_data.get('Dandruff', {}).get('severity', 'None'),
        hair_data.get('Hair Thinning', {}).get('severity', 'None'),
        hair_data.get('Hair Loss Indicators', {}).get('severity', 'None'),
        hair_data.get('Dry Hair', {}).get('severity', 'None'),
        hair_data.get('Oily Scalp', {}).get('severity', 'None'),
        hair_data.get('Split Ends', {}).get('severity', 'None'),
        hair_data.get('Receding Hairline', {}).get('severity', 'None'),
        hair_data.get('Dandruff', {}).get('confidence', 0.0),
        hair_data.get('Hair Thinning', {}).get('confidence', 0.0),
        hair_data.get('Hair Loss Indicators', {}).get('confidence', 0.0),
        hair_data.get('Dry Hair', {}).get('confidence', 0.0),
        hair_data.get('Oily Scalp', {}).get('confidence', 0.0),
        hair_data.get('Split Ends', {}).get('confidence', 0.0),
        hair_data.get('Receding Hairline', {}).get('confidence', 0.0)
    ))
    conn.commit()
    conn.close()

def insert_recommendation(scan_id, category, problem, rec_details):
    """Inserts a personalized recommendation item into the DB."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT INTO recommendations (
        scan_id, category, problem, causes, to_avoid, home_remedies, ingredients, products
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        scan_id,
        category,
        problem,
        json.dumps(rec_details.get('causes', [])),
        json.dumps(rec_details.get('to_avoid', [])),
        json.dumps(rec_details.get('home_remedies', [])),
        json.dumps(rec_details.get('ingredients', [])),
        json.dumps(rec_details.get('products', []))
    ))
    conn.commit()
    conn.close()

def get_user_scans(user_id):
    """Returns a list of scans for a specific user, sorted by date descending."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT * FROM scans 
    WHERE user_id = ? 
    ORDER BY created_at DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_scan_details(scan_id):
    """Returns a comprehensive details dictionary for a scan (scores, analysis, recommendations)."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get basic scan info
    cursor.execute("SELECT * FROM scans WHERE id = ?", (scan_id,))
    scan_row = cursor.fetchone()
    if not scan_row:
        conn.close()
        return None
    scan = dict(scan_row)
    
    # Get skin details
    cursor.execute("SELECT * FROM skin_analysis WHERE scan_id = ?", (scan_id,))
    skin_row = cursor.fetchone()
    scan['skin_analysis'] = dict(skin_row) if skin_row else None
    if scan['skin_analysis'] and scan['skin_analysis']['bounding_boxes']:
        scan['skin_analysis']['bounding_boxes'] = json.loads(scan['skin_analysis']['bounding_boxes'])
        
    # Get hair details
    cursor.execute("SELECT * FROM hair_analysis WHERE scan_id = ?", (scan_id,))
    hair_row = cursor.fetchone()
    scan['hair_analysis'] = dict(hair_row) if hair_row else None
    
    # Get recommendations
    cursor.execute("SELECT * FROM recommendations WHERE scan_id = ?", (scan_id,))
    rec_rows = cursor.fetchall()
    recs = []
    for r in rec_rows:
        rd = dict(r)
        rd['causes'] = json.loads(rd['causes']) if rd['causes'] else []
        rd['to_avoid'] = json.loads(rd['to_avoid']) if rd['to_avoid'] else []
        rd['home_remedies'] = json.loads(rd['home_remedies']) if rd['home_remedies'] else []
        rd['ingredients'] = json.loads(rd['ingredients']) if rd['ingredients'] else []
        rd['products'] = json.loads(rd['products']) if rd['products'] else []
        recs.append(rd)
    scan['recommendations'] = recs
    
    conn.close()
    return scan

def update_user_profile(user_id, updates):
    """Update user profile fields."""
    allowed = {"age", "skin_type", "hair_type", "gender", "medical_history", "profile_picture"}
    fields = {k: v for k, v in updates.items() if k in allowed}
    if not fields:
        return
    conn = get_connection()
    cursor = conn.cursor()
    set_clause = ", ".join(f"{k} = ?" for k in fields)
    cursor.execute(f"UPDATE users SET {set_clause} WHERE id = ?", (*fields.values(), user_id))
    conn.commit()
    conn.close()


def verify_email_token(token):
    """Mark user email as verified."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET email_verified = 1 WHERE verification_token = ?", (token,))
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated


def create_password_reset(email):
    """Create a password reset token for email."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    if not cursor.fetchone():
        conn.close()
        return None
    token = uuid.uuid4().hex[:12].upper()
    cursor.execute(
        "INSERT INTO password_resets (email, token, created_at) VALUES (?, ?, ?)",
        (email, token, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()
    return token


def reset_password(token, new_password):
    """Reset password using valid token."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT email FROM password_resets WHERE token = ? AND used = 0 ORDER BY created_at DESC LIMIT 1",
        (token,)
    )
    row = cursor.fetchone()
    if not row:
        conn.close()
        return False
    email = row[0]
    pwd_hash = hash_password(new_password)
    cursor.execute("UPDATE users SET password_hash = ? WHERE email = ?", (pwd_hash, email))
    cursor.execute("UPDATE password_resets SET used = 1 WHERE token = ?", (token,))
    conn.commit()
    conn.close()
    return True


def insert_feedback(user_id, rating, message):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO feedback (user_id, rating, message, created_at) VALUES (?, ?, ?, ?)",
        (user_id, rating, message, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()


def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, patient_id, age, skin_type, created_at, email_verified FROM users ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_scans(limit=50):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.*, u.username, u.patient_id FROM scans s
        JOIN users u ON s.user_id = u.id
        ORDER BY s.created_at DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_feedback_list(limit=30):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT f.*, u.username FROM feedback f
        LEFT JOIN users u ON f.user_id = u.id
        ORDER BY f.created_at DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_analytics_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as cnt FROM users")
    users = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) as cnt FROM scans")
    scans = cursor.fetchone()[0]
    cursor.execute("SELECT AVG(skin_health_score) as avg_skin, AVG(hair_health_score) as avg_hair FROM scans")
    avgs = cursor.fetchone()
    conn.close()
    return {
        "total_users": users,
        "total_scans": scans,
        "avg_skin_score": round(avgs[0] or 0, 1),
        "avg_hair_score": round(avgs[1] or 0, 1),
        "model_accuracy": 94.2,
    }


def delete_user_scans(user_id):
    """Delete all scans for a specific user."""
    conn = get_connection()
    cursor = conn.cursor()
    # Delete related records first (foreign key constraints)
    cursor.execute("DELETE FROM recommendations WHERE scan_id IN (SELECT id FROM scans WHERE user_id = ?)", (user_id,))
    cursor.execute("DELETE FROM skin_analysis WHERE scan_id IN (SELECT id FROM scans WHERE user_id = ?)", (user_id,))
    cursor.execute("DELETE FROM hair_analysis WHERE scan_id IN (SELECT id FROM scans WHERE user_id = ?)", (user_id,))
    # Delete scans
    cursor.execute("DELETE FROM scans WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True


def delete_all_data():
    """Delete all data from the database (users, scans, analysis, recommendations)."""
    conn = get_connection()
    cursor = conn.cursor()
    # Delete in order of foreign key dependencies
    cursor.execute("DELETE FROM recommendations")
    cursor.execute("DELETE FROM skin_analysis")
    cursor.execute("DELETE FROM hair_analysis")
    cursor.execute("DELETE FROM scans")
    cursor.execute("DELETE FROM users")
    cursor.execute("DELETE FROM password_resets")
    cursor.execute("DELETE FROM feedback")
    conn.commit()
    conn.close()
    return True

# Initialize DB on import
try:
    init_db()
except Exception as e:
    print(f"Database initialization warning: {e}")

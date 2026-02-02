import sqlite3
import json
from datetime import datetime

DB_NAME = "farm_data.db"

def init_db():
    """Initialize the SQLite database with required tables."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Table for latest animal state
    c.execute('''CREATE TABLE IF NOT EXISTS animals (
                    id TEXT PRIMARY KEY,
                    lat REAL,
                    lng REAL,
                    temp REAL,
                    movement REAL,
                    status TEXT,
                    last_updated TIMESTAMP
                )''')

    # Table for historical data (for charts)
    c.execute('''CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    animal_id TEXT,
                    lat REAL,
                    lng REAL,
                    temp REAL,
                    movement REAL,
                    timestamp TIMESTAMP
                )''')

    # Table for security alerts
    c.execute('''CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    animal_id TEXT,
                    alert_type TEXT,
                    message TEXT,
                    timestamp TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )''')
    
    conn.commit()
    conn.close()
    print(f"Database {DB_NAME} initialized.")

def update_animal_state(data, status):
    """Update current state and log history."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    now = datetime.now()
    
    # Upsert current state
    c.execute('''INSERT OR REPLACE INTO animals (id, lat, lng, temp, movement, status, last_updated)
                 VALUES (?, ?, ?, ?, ?, ?, ?)''',
              (data['id'], data['lat'], data['lng'], data['temp'], data['movement'], status, now))
    
    # Log history
    c.execute('''INSERT INTO history (animal_id, lat, lng, temp, movement, timestamp)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              (data['id'], data['lat'], data['lng'], data['temp'], data['movement'], now))
    
    conn.commit()
    conn.close()

def log_alert(animal_id, alert_type, message):
    """Log a security or health alert."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    now = datetime.now()
    c.execute('''INSERT INTO alerts (animal_id, alert_type, message, timestamp)
                 VALUES (?, ?, ?, ?)''',
              (animal_id, alert_type, message, now))
    conn.commit()
    conn.close()

def get_latest_data():
    """Retrieve all animals' latest state."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM animals")
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_history(animal_id, limit=20):
    """Retrieve history for charts."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM history WHERE animal_id = ? ORDER BY timestamp DESC LIMIT ?", (animal_id, limit))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows][::-1]  # Reverse to show chronological order

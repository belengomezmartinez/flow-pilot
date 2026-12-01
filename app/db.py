import sqlite3
import json
from datetime import datetime

DB_PATH = "flowpilot.db"

def init_db():
    """Inicializa la base de datos SQLite creando la tabla de historial si no existe."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS process_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            process_name TEXT,
            created_at TEXT,
            main_bottleneck TEXT,
            avg_bottleneck_days REAL,
            total_events INTEGER,
            metrics_json TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_analysis(filename: str, process_name: str, metrics: dict):
    """Guarda un análisis en la base de datos."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO process_history (filename, process_name, created_at, main_bottleneck, avg_bottleneck_days, total_events, metrics_json)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        filename,
        process_name,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        metrics.get("main_bottleneck"),
        metrics.get("avg_bottleneck_days"),
        metrics.get("total_events"),
        json.dumps(metrics)
    ))
    conn.commit()
    conn.close()

def get_previous_analysis(process_name: str = None):
    """Obtiene el último análisis guardado para realizar la comparativa."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if process_name:
        cursor.execute("""
            SELECT filename, created_at, main_bottleneck, avg_bottleneck_days, total_events, metrics_json
            FROM process_history
            WHERE process_name = ?
            ORDER BY id DESC
            LIMIT 1 OFFSET 1
        """, (process_name,))
    else:
        cursor.execute("""
            SELECT filename, created_at, main_bottleneck, avg_bottleneck_days, total_events, metrics_json
            FROM process_history
            ORDER BY id DESC
            LIMIT 1 OFFSET 1
        """)
        
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "filename": row[0],
            "created_at": row[1],
            "main_bottleneck": row[2],
            "avg_bottleneck_days": row[3],
            "total_events": row[4],
            "metrics": json.loads(row[5])
        }
    return None

def get_all_history():
    """Recupera todo el historial de ejecuciones para el panel de tendencias."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, filename, process_name, created_at, main_bottleneck, avg_bottleneck_days, total_events
        FROM process_history
        ORDER BY id ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    
    history = []
    for r in rows:
        history.append({
            "id": r[0],
            "filename": r[1],
            "process_name": r[2],
            "created_at": r[3],
            "main_bottleneck": r[4],
            "avg_bottleneck_days": r[5],
            "total_events": r[6]
        })
    return history

import sqlite3
import json
import os

DB_PATH = "data/cve_database.db"

def create_database_schema():
    """Creates the CVE database and tables."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create cves table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cves (
        id TEXT PRIMARY KEY,
        description TEXT,
        severity TEXT,
        type TEXT,
        ethical_notes TEXT
    )
    """)

    # Create technologies table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS technologies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE
    )
    """)

    # Create cve_technologies table for many-to-many relationship
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cve_technologies (
        cve_id TEXT,
        technology_id INTEGER,
        version TEXT,
        FOREIGN KEY (cve_id) REFERENCES cves (id),
        FOREIGN KEY (technology_id) REFERENCES technologies (id),
        PRIMARY KEY (cve_id, technology_id)
    )
    """)

    conn.commit()
    conn.close()
    print("Database schema created successfully.")

def ingest_jsonl_data():
    """Ingests CVE data from the JSONL file."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    with open("data/cves.jsonl", "r") as f:
        for line in f:
            cve_data = json.loads(line)
            
            # Insert into cves table
            cursor.execute("""
            INSERT OR IGNORE INTO cves (id, description, severity, type, ethical_notes)
            VALUES (?, ?, ?, ?, ?)
            """, (
                cve_data.get("id"),
                cve_data.get("description"),
                cve_data.get("severity"),
                cve_data.get("type"),
                cve_data.get("ethical_notes")
            ))

            # Insert into technologies and cve_technologies tables
            for component in cve_data.get("affected_components", []):
                cursor.execute("INSERT OR IGNORE INTO technologies (name) VALUES (?)", (component,))
                cursor.execute("SELECT id FROM technologies WHERE name = ?", (component,))
                tech_id = cursor.fetchone()[0]
                
                cursor.execute("""
                INSERT OR IGNORE INTO cve_technologies (cve_id, technology_id)
                VALUES (?, ?)
                """, (cve_data.get("id"), tech_id))

    conn.commit()
    conn.close()
    print("JSONL data ingested successfully.")

if __name__ == "__main__":
    create_database_schema()
    ingest_jsonl_data()
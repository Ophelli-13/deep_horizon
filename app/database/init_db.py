import pymysql
import os
from app.database.connection import get_db

def create_database_if_not_exists():
    connection = pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=int(os.getenv("DB_PORT")),
        autocommit=True
    )
    with connection.cursor() as cursor:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {os.getenv('DB_NAME')} CHARACTER SET utf8mb4")
    connection.close()

def init_database():
    create_database_if_not_exists()
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id CHAR(36) PRIMARY KEY,
            name VARCHAR(50) NOT NULL,
            gold INT DEFAULT 0,
            depth INT DEFAULT 0,
            current_biome VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS player_state (
            player_id CHAR(36) PRIMARY KEY,
            inventory_snapshot JSON,
            equipment_snapshot JSON,
            FOREIGN KEY (player_id) REFERENCES players(id)
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS player_minerals (
            player_id CHAR(36),
            mineral VARCHAR(50),
            quantity INT DEFAULT 0,
            PRIMARY KEY (player_id, mineral),
            FOREIGN KEY (player_id) REFERENCES players(id)
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS abyss_layers (
            depth INT PRIMARY KEY,
            biome_id INT,
            danger_level INT,
            min_time_required INT
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS player_layers (
            player_id CHAR(36),
            depth INT,
            entered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (player_id, depth),
            FOREIGN KEY (player_id) REFERENCES players(id)
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS player_equipment (
            player_id CHAR(36),
            equipment_type VARCHAR(50), -- ex: 'pickaxe', 'armor', 'lantern'
            level INT DEFAULT 1,
            PRIMARY KEY (player_id, equipment_type),
            FOREIGN KEY (player_id) REFERENCES players(id)
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs (
        id INT AUTO_INCREMENT PRIMARY KEY,
        player_id CHAR(36),
        event_type VARCHAR(50), -- 'descent', 'sale', 'upgrade'
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (player_id) REFERENCES players(id)
        )
        """)
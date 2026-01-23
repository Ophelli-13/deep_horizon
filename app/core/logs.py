from app.database.connection import get_db

def add_log(player_id, event_type, description):
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute(
            "INSERT INTO activity_logs (player_id, event_type, description) VALUES (%s, %s, %s)",
            (player_id, event_type, description)
        )
    db.commit()

def get_recent_logs(player_id, limit=5):
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute(
            "SELECT event_type, description, created_at FROM activity_logs WHERE player_id = %s ORDER BY created_at DESC LIMIT %s",
            (player_id, limit)
        )
        return cursor.fetchall()
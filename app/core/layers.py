from datetime import datetime
from app.database.connection import get_db
from app.core.abyss import get_or_create_layer

def enter_layer(player_id, depth):
    db = get_db()
    with db.cursor() as cursor:
        
        cursor.execute(
            """
            INSERT INTO player_layers (player_id, depth, entered_at)
            VALUES (%s, %s, NOW())
            ON DUPLICATE KEY UPDATE entered_at = NOW()
            """,
            (player_id, depth)
        )
    
    db.commit()

def can_descend(player_id, depth):
    db = get_db()
    layer = get_or_create_layer(depth)

    with db.cursor() as cursor:
        
        cursor.execute(
            """
            SELECT TIMESTAMPDIFF(SECOND, entered_at, NOW()) as elapsed
            FROM player_layers
            WHERE player_id = %s AND depth = %s
            """,
            (player_id, depth)
        )
        record = cursor.fetchone()

    if not record or record["elapsed"] is None:
        
        enter_layer(player_id, depth)
        return False, layer["min_time_required"]
    
    elapsed = record["elapsed"]

    if elapsed >= layer["min_time_required"]:
        return True, 0
    
    return False, int(layer["min_time_required"] - elapsed)
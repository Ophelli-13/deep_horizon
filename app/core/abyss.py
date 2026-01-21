import time
from app.database.connection import get_db

BASE_TIME_PER_LAYER = 5

def get_or_create_layer(depth):
    db = get_db()

    with db.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM abyss_layers WHERE depth = %s",
            (depth,)
        )
        layer = cursor.fetchone()

        if layer:
            return layer
        
        biome_name = "Abismo Inicial"
        danger_level = 1 + depth // 10
        min_time =  BASE_TIME_PER_LAYER + depth

        cursor.execute(
            """
            INSERT INTO abyss_layers (depth, biome_id, danger_level, min_time_required)
            values (%s, %s, %s, %s)
            """,
            (depth, None, danger_level, min_time)
        )
    return {
        "depth": depth,
        "biome": biome_name,
        "danger_level": danger_level,
        "min_time_required": min_time,
    }
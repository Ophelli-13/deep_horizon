import random
from app.database.connection import get_db
from app.data.biomes import BIOMES

def get_or_create_layer(depth):
    db = get_db()
    
    with db.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM abyss_layers WHERE depth = %s",
            (depth,)
        )
        layer = cursor.fetchone()

        if layer:
            
            biome_index = min(depth // 10, len(BIOMES) - 1)
            return {
                "depth": layer["depth"],
                "danger_level": layer["danger_level"],
                "min_time_required": layer["min_time_required"],
                "biome": BIOMES[biome_index].name
            }

        
        danger_level = 1 + depth // 10
        min_time = 5 + depth
        biome_index = min(depth // 10, len(BIOMES) - 1)
        selected_biome = BIOMES[biome_index]

        cursor.execute(
            """
            INSERT INTO abyss_layers (depth, biome_id, danger_level, min_time_required)
            VALUES (%s, %s, %s, %s)
            """,
            (depth, None, danger_level, min_time)
        )
        db.commit()

    return {
        "depth": depth,
        "danger_level": danger_level,
        "min_time_required": min_time,
        "biome": selected_biome.name
    }
import time
from app.database.connection import get_db
from app.core.abyss import get_or_create_layer

_last_descent = {}

def descend(player_id):
    db = get_db()

    with db.cursor() as cursor:
        cursor.execute(
            "SELECT depth FROM players WHERE id = %s",
            (player_id,)
        )
        player = cursor.fetchone()

        if not player:
            return None, "Jogador não encontrado."
        
    current_depth = player["depth"]
    current_time = time.time()

    last_time = _last_descent.get(player_id, 0)
    layer = get_or_create_layer(current_depth)

    if current_time - last_time < layer["min_time_required"]:
        remaining = int(layer["min_timne_required"] - (current_time - last_time))
        return None, f"Ainda é cedo para descer. Aguarde {remaining}s."
    
    new_depth = current_depth + 1

    with db.cursor() as cursor:
        cursor.execute(
            """
            UPDATE players
            SET depth = %s, current_biome = %s
            WHERE id = %s            
            """,
            (new_depth, "Abismo Inicial", player_id)
        )
    _last_descent[player_id] = current_time

    return {
        "new_depth": new_depth,
        "biome": "Abismo Inicial",
    }, "Você desce mais fundo  no abismo. A escuridão se intensifica."
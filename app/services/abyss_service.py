from app.database.connection import get_db
from app.core.abyss import get_or_create_layer
from app.core.layers import enter_layer, can_descend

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

    allowed, remaining = can_descend(player_id, current_depth)

    if not allowed:
        return None, f"A camada ainda não foi totalmente explorada. Aguarde {remaining}s."

    new_depth = current_depth + 1
    get_or_create_layer(new_depth)

    with db.cursor() as cursor:
        cursor.execute(
            """
            UPDATE players
            SET depth = %s, current_biome = %s
            WHERE id = %s
            """,
            (new_depth, "Abismo Inicial", player_id)
        )

    enter_layer(player_id, new_depth)

    return {
        "new_depth": new_depth,
        "biome": "Abismo Inicial"
    }, "Você avança para uma camada mais profunda. O abismo reage à sua presença."

from app.database.connection import get_db
from app.core.layers import enter_layer, can_descend
from app.abyss.generator import AbyssGenerator


generator = AbyssGenerator(seed=42)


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

    
    layer = generator.generate_layer(new_depth)

    
    with db.cursor() as cursor:
        cursor.execute(
            """
            UPDATE players
            SET depth = %s,
                current_biome = %s
            WHERE id = %s
            """,
            (new_depth, layer["biome"], player_id)
        )
        db.commit()

    
    enter_layer(player_id, new_depth)

    
    narrative = (
        f"Você desce para a camada {new_depth}. "
        f"O abismo se transforma ao seu redor, revelando o bioma "
        f"'{layer['biome']}'."
    )

    return layer, narrative

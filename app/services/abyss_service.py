import random
from app.database.connection import get_db
from app.core.layers import can_descend, enter_layer

def apply_hazards(depth):
    """
    Hazards REAIS:
    - Aumentam tempo
    - Reduzem minérios
    """
    time_modifier = 1.0
    mineral_modifier = 1.0

    if depth % 5 == 0:
        time_modifier += 0.25
        mineral_modifier -= 0.2

    if depth % 10 == 0:
        time_modifier += 0.5
        mineral_modifier -= 0.4

    return max(time_modifier, 1.0), max(mineral_modifier, 0.1)


def obtain_minerals(player_id, depth, mineral_modifier):
    db = get_db()

    with db.cursor() as cursor:
        cursor.execute("SELECT name FROM minerals")
        minerals = cursor.fetchall()

        if not minerals:
            return []

        obtained = []

        for mineral in minerals:
            base_qty = random.randint(0, 2)
            final_qty = int(base_qty * mineral_modifier)

            if final_qty <= 0:
                continue

            cursor.execute(
                """
                INSERT INTO player_minerals (player_id, mineral, quantity)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE quantity = quantity + %s
                """,
                (player_id, mineral["name"], final_qty, final_qty)
            )

            obtained.append({
                "mineral": mineral["name"],
                "quantity": final_qty
            })

    db.commit()
    return obtained


def descend(player_id):
    db = get_db()

    with db.cursor() as cursor:
        cursor.execute(
            "SELECT depth FROM players WHERE id = %s",
            (player_id,)
        )
        player = cursor.fetchone()

    if not player:
        return None, "Player não encontrado."

    current_depth = player["depth"]
    next_depth = current_depth + 1

    time_modifier, mineral_modifier = apply_hazards(next_depth)

    can_go, remaining = can_descend(player_id, current_depth, time_modifier)

    if not can_go:
        return None, f"Aguarde {remaining}s para descer."

    minerals = obtain_minerals(player_id, next_depth, mineral_modifier)

    with db.cursor() as cursor:
        cursor.execute(
            """
            UPDATE players
            SET depth = %s
            WHERE id = %s
            """,
            (next_depth, player_id)
        )

    db.commit()
    enter_layer(player_id, next_depth)

    return {
        "depth": next_depth,
        "minerals_obtained": minerals
    }, "Você desce mais fundo no abismo."

from app.database.connection import get_db
from app.core.abyss import get_or_create_layer
from app.core.layers import enter_layer, can_descend
from app.core.hazards import (
    get_hazards_for_depth,
    apply_hazard_modifiers,
    apply_rarity_modifier
)
from app.data.minerals import MINERALS
import random

def descend(player_id):
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute("SELECT depth FROM players WHERE id = %s", (player_id,))
        player = cursor.fetchone()
        if not player:
            return None, "Jogador não encontrado."

    current_depth = player["depth"]
    allowed, remaining = can_descend(player_id, current_depth)

    if not allowed:
        return None, f"A camada ainda não foi totalmente explorada. Aguarde {remaining}s."

    new_depth = current_depth + 1
    layer = get_or_create_layer(new_depth)

    hazard_names = get_hazards_for_depth(new_depth)
    modifiers = apply_hazard_modifiers(hazard_names)

    minerals_found = obtain_minerals(
        player_id,
        modifiers["mineral_modifier"],
        modifiers["rare_loot_modifier"]
    )

    effective_danger = layer["danger_level"] + modifiers["danger_modifier"]
    effective_time = int(layer["min_time_required"] * modifiers["time_modifier"])

    with db.cursor() as cursor:
        cursor.execute(
            "UPDATE players SET depth = %s, current_biome = %s WHERE id = %s",
            (new_depth, layer["biome"], player_id)
        )
    db.commit()
    enter_layer(player_id, new_depth)

    report = {
        "depth": new_depth,
        "biome": layer["biome"],
        "danger_level": effective_danger,
        "time_required": effective_time,
        "hazards": hazard_names,
        "minerals_found": minerals_found
    }
    return report, build_narrative(layer, hazard_names, minerals_found)

def obtain_minerals(player_id, efficiency_modifier, rare_modifier):
    db = get_db()
    found = {}
    with db.cursor() as cursor:
        for name, data in MINERALS.items():
            
            chance = (1.0 / data["rarity"]) * rare_modifier
            if random.random() <= chance:
                quantity = max(1, int(random.randint(1, 3) * efficiency_modifier))
                cursor.execute("""
                    INSERT INTO player_minerals (player_id, mineral, quantity)
                    VALUES (%s, %s, %s)
                    ON DUPLICATE KEY UPDATE quantity = quantity + %s
                """, (player_id, name, quantity, quantity))
                found[name] = quantity
    db.commit()
    return found

def build_narrative(layer, hazards, minerals):
    text = f"Você alcança a camada {layer['depth']} ({layer['biome']}). "
    if hazards:
        text += f"O ambiente apresenta perigos como {', '.join(hazards)}. "
    text += "Você extraiu recursos." if minerals else "Nada foi minerado aqui."
    return text
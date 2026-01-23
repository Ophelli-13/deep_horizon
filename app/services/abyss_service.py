from app.database.connection import get_db
from app.core.abyss import get_or_create_layer
from app.core.layers import enter_layer, can_descend
from app.data.minerals import MINERALS
from app.services.equipment_service import get_player_modifiers
from app.core.logs import add_log
from app.core.hazards import (
    get_hazards_for_depth,
    apply_hazard_modifiers,
    apply_rarity_modifier
)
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
    env_mods = apply_hazard_modifiers(hazard_names)
    player_mods = get_player_modifiers(player_id)

    effective_mineral_mod = env_mods["mineral_modifier"] * player_mods["mineral_modifier"]
    effective_time_mod = env_mods["time_modifier"] * player_mods["time_modifier"]
    effective_danger = max(0, (layer["danger_level"] + env_mods["danger_modifier"]) - player_mods["danger_mitigation"])
    
    effective_time_seconds = int(layer["min_time_required"] * effective_time_mod)

    minerals_found = obtain_minerals(
        player_id,
        effective_mineral_mod,
        env_mods["rare_loot_modifier"]
    )

    with db.cursor() as cursor:
        cursor.execute(
            "UPDATE players SET depth = %s, current_biome = %s WHERE id = %s",
            (new_depth, layer["biome"], player_id)
        )
    db.commit()
    
    enter_layer(player_id, new_depth)

    narrative = build_narrative(layer, hazard_names, minerals_found)
    add_log(player_id, "descent", narrative)

    report = {
        "depth": new_depth,
        "biome": layer["biome"],
        "danger_level": effective_danger,
        "time_required": effective_time_seconds,
        "hazards": hazard_names,
        "minerals_found": minerals_found
    }
    return report, narrative

def obtain_minerals(player_id, depth, efficiency_modifier, rare_modifier):
    db = get_db()
    found = {}
    
    with db.cursor() as cursor:
        for name, data in MINERALS.items():
            min_depth_required = (data["rarity"] - 1) * 50
            
            if depth < min_depth_required:
                continue 

            depth_bonus = (depth - min_depth_required) / 1000 
            
            chance = ((1.0 / (data["rarity"] * 2)) + depth_bonus) * rare_modifier
            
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
    if minerals:
        minerais_str = ", ".join([f"{q}x {m}" for m, q in minerals.items()])
        text += f"Recursos extraídos: {minerais_str}."
    else:
        text += "A área parece estéril, nada foi minerado."
    return text
import random
from app.database.connection import get_db
from app.data.minerals import MINERALS
from app.data.biomes import BIOMES
from app.services.equipment_service import get_player_modifiers
from app.core.logs import add_log

def obtain_minerals(player_id, depth, efficiency_modifier, rare_modifier):
    
    db = get_db()
    found = {}
    
    with db.cursor() as cursor:
        for name, data in MINERALS.items():
            
            min_depth_required = (data["rarity"] - 1) * 60
            
            if depth < min_depth_required:
                continue

            
            depth_bonus = (depth - min_depth_required) / 800 
            
            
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

def get_biome_by_depth(depth):
    
    for b_name, b_data in BIOMES.items():
        if b_data["range"][0] <= depth <= b_data["range"][1]:
            return b_name, b_data
    
    
    return "Vazio Absoluto", {"danger_level": 10, "rare_loot_modifier": 1.5}

def descend(player_id):
    
    db = get_db()
    
    with db.cursor() as cursor:
        cursor.execute("SELECT depth, current_biome FROM players WHERE id = %s", (player_id,))
        player = cursor.fetchone()
        
        if not player:
            return None, "Jogador não encontrado."

        
        mods = get_player_modifiers(player_id)
        
        
        dist_per_click = 10
        new_depth = player["depth"] + dist_per_click
        
        
        biome_name, biome_data = get_biome_by_depth(new_depth)
        
       
        danger_level = biome_data["danger_level"]
       
        final_damage = max(0, danger_level - mods["danger_mitigation"])
        
        
        minerals_found = obtain_minerals(
            player_id, 
            new_depth, 
            mods["mineral_modifier"], 
            1.0 
        )

        
        cursor.execute(
            "UPDATE players SET depth = %s, current_biome = %s WHERE id = %s",
            (new_depth, biome_name, player_id)
        )
        
        
        log_msg = f"Desceu para {new_depth}m no bioma {biome_name}."
        if final_damage > 0:
            log_msg += f" Sofreu {final_damage} de dano ambiental."
        if minerals_found:
            log_msg += f" Encontrou: {', '.join([f'{q}x {m}' for m, q in minerals_found.items()])}."
            
        add_log(player_id, "exploration", log_msg)

    db.commit()
    
    return {
        "new_depth": new_depth,
        "biome": biome_name,
        "damage_taken": final_damage,
        "minerals_found": minerals_found,
        "message": "A jornada continua rumo ao desconhecido..." if new_depth < 500 else "Você está explorando profundidades lendárias!"
    }, log_msg
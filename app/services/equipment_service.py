from app.database.connection import get_db
from app.data.equipment import EQUIPMENT_DATA

def get_available_store_items(player_id):
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute("SELECT depth FROM players WHERE id = %s", (player_id,))
        player = cursor.fetchone()
        
        if not player:
            return None, "Jogador não encontrado."

        player_depth = player["depth"]
        store_items = []

        for eq_id, data in EQUIPMENT_DATA.items():
            
            if player_depth >= data["min_depth"]:
                cursor.execute(
                    "SELECT level FROM player_equipment WHERE player_id = %s AND equipment_type = %s",
                    (player_id, eq_id)
                )
                eq_record = cursor.fetchone()
                current_level = eq_record["level"] if eq_record else 0
                
                next_cost = data["base_cost"] * (current_level + 1)
                
                store_items.append({
                    "id": eq_id,
                    "name": data["name"],
                    "current_level": current_level,
                    "next_upgrade_cost": next_cost,
                    "stat_affected": data["stat"]
                })
        
        return store_items, "Loja carregada."

def buy_upgrade(player_id, equipment_type):
    if equipment_type not in EQUIPMENT_DATA:
        return None, "Equipamento inválido."

    db = get_db()
    data = EQUIPMENT_DATA[equipment_type]

    with db.cursor() as cursor:
        cursor.execute("SELECT gold, depth FROM players WHERE id = %s", (player_id,))
        player = cursor.fetchone()
        
        if not player:
            return None, "Jogador não encontrado."

        # Restrição de Profundidade
        if player["depth"] < data["min_depth"]:
            return None, f"Profundidade insuficiente. Requer nível {data['min_depth']}."

        cursor.execute(
            "SELECT level FROM player_equipment WHERE player_id = %s AND equipment_type = %s",
            (player_id, equipment_type)
        )
        eq_record = cursor.fetchone()
        current_level = eq_record["level"] if eq_record else 0
        
        cost = data["base_cost"] * (current_level + 1)

        if player["gold"] < cost:
            return None, f"Ouro insuficiente. Necessário: {cost}"

        cursor.execute("UPDATE players SET gold = gold - %s WHERE id = %s", (cost, player_id))
        
        cursor.execute("""
            INSERT INTO player_equipment (player_id, equipment_type, level)
            VALUES (%s, %s, 1)
            ON DUPLICATE KEY UPDATE level = level + 1
        """, (player_id, equipment_type))
        
    db.commit()
    return {"new_level": current_level + 1, "cost_paid": cost}, "Upgrade realizado!"



def get_player_modifiers(player_id):
    
    db = get_db()
    mods = {"mineral_modifier": 1.0, "time_modifier": 1.0, "danger_mitigation": 0}
    
    with db.cursor() as cursor:
        cursor.execute("SELECT equipment_type, level FROM player_equipment WHERE player_id = %s", (player_id,))
        items = cursor.fetchall()
        
        for item in items:
            type_key = item["equipment_type"]
            level = item["level"]
            data = EQUIPMENT_DATA[type_key]
            
            if type_key == "pickaxe":
                mods["mineral_modifier"] += (level * 0.2) 
            elif type_key == "lantern":
                mods["time_modifier"] *= (0.95 ** level) 
            elif type_key == "armor":
                mods["danger_mitigation"] += level 
                
    return mods
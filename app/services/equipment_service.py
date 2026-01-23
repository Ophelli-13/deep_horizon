from app.database.connection import get_db
from app.data.equipment import EQUIPMENT_DATA
from app.core.logs import add_log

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
                
                store_items.append({
                    "id": eq_id,
                    "name": data["name"],
                    "cost_gold": data["base_cost"],
                    "required_material": data["crafting_material"],
                    "current_level": current_level,
                    "stat_affected": data["stat"]
                })
        
        return store_items, "Loja de Forja carregada com sucesso."

def buy_upgrade(player_id, equipment_id):
    
    if equipment_id not in EQUIPMENT_DATA:
        return None, "Equipamento inválido."

    db = get_db()
    data = EQUIPMENT_DATA[equipment_id]
    mineral_req = data["crafting_material"]["mineral"]
    qty_req = data["crafting_material"]["quantity"]

    with db.cursor() as cursor:
        
        cursor.execute("SELECT gold, depth FROM players WHERE id = %s", (player_id,))
        player = cursor.fetchone()
        
        if not player:
            return None, "Jogador não encontrado."

        
        cursor.execute(
            "SELECT quantity FROM player_minerals WHERE player_id = %s AND mineral = %s",
            (player_id, mineral_req)
        )
        inv_record = cursor.fetchone()
        current_mineral_qty = inv_record["quantity"] if inv_record else 0

        
        if player["depth"] < data["min_depth"]:
            return None, f"Profundidade insuficiente. Requer nível {data['min_depth']}."
        
        if player["gold"] < data["base_cost"]:
            return None, f"Ouro insuficiente. Custo: {data['base_cost']}."
            
        if current_mineral_qty < qty_req:
            return None, f"Materiais insuficientes. Você precisa de {qty_req}x {mineral_req}."

        
        cursor.execute("UPDATE players SET gold = gold - %s WHERE id = %s", (data["base_cost"], player_id))
        
        
        cursor.execute(
            "UPDATE player_minerals SET quantity = quantity - %s WHERE player_id = %s AND mineral = %s",
            (qty_req, player_id, mineral_req)
        )
        
        
        cursor.execute("""
            INSERT INTO player_equipment (player_id, equipment_type, level)
            VALUES (%s, %s, 1)
            ON DUPLICATE KEY UPDATE level = level + 1
        """, (player_id, equipment_id))
        
        
        add_log(player_id, "upgrade", f"Forjou {data['name']} usando {qty_req}x {mineral_req}.")
        
    db.commit()
    return {"item": data["name"], "cost_paid": data["base_cost"]}, "Equipamento forjado com sucesso!"

def get_player_modifiers(player_id):
    
    db = get_db()
    
    mods = {
        "mineral_modifier": 1.0, 
        "time_modifier": 1.0, 
        "danger_mitigation": 0
    }
    
    with db.cursor() as cursor:
        cursor.execute("SELECT equipment_type, level FROM player_equipment WHERE player_id = %s", (player_id,))
        player_items = cursor.fetchall()
        
        for item in player_items:
            config = EQUIPMENT_DATA.get(item["equipment_type"])
            if config:
                level = item["level"]
                stat = config["stat"]
                
                if stat == "mineral_modifier":
                   
                    mods["mineral_modifier"] += (config["multiplier"] - 1) * level
                elif stat == "time_modifier":
                    
                    mods["time_modifier"] *= (config["multiplier"] ** level)

                elif stat == "danger_mitigation":
                    mods["danger_mitigation"] += config["multiplier"] * level
                
    return mods
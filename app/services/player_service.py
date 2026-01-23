import uuid
from app.database.connection import get_db
from app.models.player import Player
from app.persistence.player_backup import save_player_backup
from app.core.layers import enter_layer
from app.data.minerals import MINERALS

INTRO_NARRATIVE = "Você se aproxima da borda do abismo. Não há retorno, apenas descida."

def create_player(name):
    db = get_db()
    player_id = str(uuid.uuid4())
    with db.cursor() as cursor:
        cursor.execute(
            "INSERT INTO players (id, name, gold, depth, current_biome) VALUES (%s, %s, %s, %s, %s)",
            (player_id, name, 0, 0, "Superfície")
        )
        cursor.execute(
            "INSERT INTO player_state (player_id, inventory_snapshot, equipment_snapshot) VALUES (%s, %s, %s)",
            (player_id, "[]", "{}")
        )
    db.commit()
    player = Player(player_id=player_id, name=name)
    save_player_backup(player.to_dict())
    enter_layer(player_id, 0)
    return {"player": player.to_dict(), "narrative": INTRO_NARRATIVE}

def get_player(player_id):
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute("SELECT * FROM players WHERE id = %s", (player_id,))
        return cursor.fetchone()

def sell_mineral(player_id, mineral, quantity):
    db = get_db()
    if mineral not in MINERALS:
        return None, "Minério desconhecido."

    with db.cursor() as cursor:
        cursor.execute(
            "SELECT quantity FROM player_minerals WHERE player_id = %s AND mineral = %s",
            (player_id, mineral)
        )
        record = cursor.fetchone()
        if not record or record["quantity"] < quantity:
            return None, "Quantidade insuficiente."

        total_value = MINERALS[mineral]["value"] * quantity
        cursor.execute(
            "UPDATE player_minerals SET quantity = quantity - %s WHERE player_id = %s AND mineral = %s",
            (quantity, player_id, mineral)
        )
        cursor.execute(
            "UPDATE players SET gold = gold + %s WHERE id = %s",
            (total_value, player_id)
        )
    db.commit()
    return {"mineral": mineral, "quantity_sold": quantity, "gold_earned": total_value}, "Venda concluída."


def get_full_player_profile(player_id):
    db = get_db()
    
    with db.cursor() as cursor:
        
        cursor.execute("SELECT * FROM players WHERE id = %s", (player_id,))
        player = cursor.fetchone()
        
        if not player:
            return None

        
        cursor.execute(
            "SELECT mineral, quantity FROM player_minerals WHERE player_id = %s", 
            (player_id,)
        )
        minerals = cursor.fetchall()

        
        cursor.execute(
            "SELECT equipment_type, level FROM player_equipment WHERE player_id = %s", 
            (player_id,)
        )
        equipment = cursor.fetchall()

    return {
        "player": {
            "id": player["id"],
            "name": player["name"],
            "gold": player["gold"],
            "depth": player["depth"],
            "current_biome": player["current_biome"]
        },
        "inventory": {m["mineral"]: m["quantity"] for m in minerals},
        "equipment": {e["equipment_type"]: e["level"] for e in equipment}
    }
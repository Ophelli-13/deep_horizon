from app.database.connection import get_db
from app.data.minerals import MINERALS
from app.core.logs import add_log, get_recent_logs
import uuid

def create_player(name):
    db = get_db()
    player_id = str(uuid.uuid4())
    
    with db.cursor() as cursor:
        cursor.execute(
            "INSERT INTO players (id, name, gold, depth, current_biome) VALUES (%s, %s, %s, %s, %s)",
            (player_id, name, 0, 0, "Superfície")
        )
        add_log(player_id, "system", f"Bem-vindo ao Deep Horizon, {name}. A descida começa agora.")
    
    db.commit()
    return player_id

def get_player(player_id):
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute("SELECT * FROM players WHERE id = %s", (player_id,))
        return cursor.fetchone()

def sell_mineral(player_id, mineral, quantity):
    if mineral not in MINERALS:
        return None, "Mineral desconhecido."

    db = get_db()
    with db.cursor() as cursor:
        cursor.execute(
            "SELECT quantity FROM player_minerals WHERE player_id = %s AND mineral = %s",
            (player_id, mineral)
        )
        record = cursor.fetchone()
        
        if not record or record["quantity"] < quantity:
            return None, "Quantidade insuficiente no inventário."

        total_value = MINERALS[mineral]["value"] * quantity

        cursor.execute(
            "UPDATE player_minerals SET quantity = quantity - %s WHERE player_id = %s AND mineral = %s",
            (quantity, player_id, mineral)
        )
        cursor.execute(
            "UPDATE players SET gold = gold + %s WHERE id = %s",
            (total_value, player_id)
        )

        msg = f"Vendeu {quantity}x {mineral} por {total_value} gold."
        add_log(player_id, "sale", msg)

    db.commit()
    return {"mineral": mineral, "quantity_sold": quantity, "gold_earned": total_value}, msg

def get_full_player_profile(player_id):
    db = get_db()
    
    with db.cursor() as cursor:
        cursor.execute("SELECT * FROM players WHERE id = %s", (player_id,))
        player = cursor.fetchone()
        
        if not player:
            return None

        cursor.execute(
            "SELECT mineral, quantity FROM player_minerals WHERE player_id = %s AND quantity > 0", 
            (player_id,)
        )
        minerals = cursor.fetchall()

        cursor.execute(
            "SELECT equipment_type, level FROM player_equipment WHERE player_id = %s", 
            (player_id,)
        )
        equipment = cursor.fetchall()


    logs = get_recent_logs(player_id, limit=5)

    return {
        "player": {
            "id": player["id"],
            "name": player["name"],
            "gold": player["gold"],
            "depth": player["depth"],
            "current_biome": player["current_biome"]
        },
        "inventory": {m["mineral"]: m["quantity"] for m in minerals},
        "equipment": {e["equipment_type"]: e["level"] for e in equipment},
        "recent_activity": logs
    }
def get_global_ranking(limit=10):
    db = get_db()
    with db.cursor() as cursor:
        # Ranking exclusivo por Profundidade
        cursor.execute("""
            SELECT name, depth, current_biome, gold
            FROM players 
            ORDER BY depth DESC, gold DESC 
            LIMIT %s
        """, (limit,))
        top_explorers = cursor.fetchall()

    return {
        "top_explorers": top_explorers
    }
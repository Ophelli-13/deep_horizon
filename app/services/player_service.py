import uuid
from app.database.connection import get_db
from app.models.player import Player
from app.persistence.player_backup import save_player_backup
from app.core.layers import enter_layer 

INTRO_NARRATIVE = (
    "Você se aproxima da borda do abismo. "
    "Não há retorno, apenas descida. "
    "O mundo acima desaparece à medida que a escuridão chama."
)

def create_player(name):
    db = get_db()
    player_id = str(uuid.uuid4())

    with db.cursor() as cursor:
        
        cursor.execute(
            """
            INSERT INTO players (id, name, gold, depth, current_biome)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (player_id, name, 0, 0, "Superfície")
        )

        
        cursor.execute(
            """
            INSERT INTO player_state (player_id, inventory_snapshot, equipment_snapshot)
            VALUES (%s, %s, %s)
            """,
            (player_id, "[]", "{}")
        )
    
    
    db.commit() 

    player = Player(player_id=player_id, name=name)
    save_player_backup(player.to_dict())

    
    enter_layer(player_id, 0)

    return {
        "player": player.to_dict(),
        "narrative": INTRO_NARRATIVE
    }

def get_player(player_id):
    db = get_db()

    with db.cursor() as cursor:
        
        cursor.execute(
            "SELECT * FROM players WHERE id = %s",
            (player_id,)
        )
        player_data = cursor.fetchone()

        if not player_data:
            return None

        
        cursor.execute(
            "SELECT * FROM player_state WHERE player_id = %s",
            (player_id,)
        )
        state_data = cursor.fetchone()

    
    player = Player(
        player_id=player_data["id"],
        name=player_data["name"]
    )
    player.gold = player_data["gold"]
    player.depth = player_data["depth"]
    player.current_biome = player_data["current_biome"]
    
    
    if state_data:
        player.inventory = state_data["inventory_snapshot"]
        player.equipment = state_data["equipment_snapshot"]

    return player.to_dict()
import json
import os

BACKUP_DIR = "app/backups"

def save_player_backup(player_dict):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    file_path = os.path.join(BACKUP_DIR, f"player_{player_dict['id']}.json")

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(player_dict, f, indent=4, ensure_ascii=False)

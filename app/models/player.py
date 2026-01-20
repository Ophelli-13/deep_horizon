class Player:
    def __init__(self, player_id, name):
        self.id = player_id
        self.name = name
        self.gold = 0
        self.depth = 0
        self.current_biome = "Superfície"
        self.inventory = []
        self.equipment = {}

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "gold": self.gold,
            "depth": self.depth,
            "current_biome": self.current_biome,
            "inventory": self.inventory,
            "equipment": self.equipment
        }

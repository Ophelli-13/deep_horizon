import random
from app.data.hazards import HAZARDS

def get_hazards_for_depth(depth):
    hazard_names = list(HAZARDS.keys())
    
    if depth < 5:
        max_hazards = 0
    elif depth < 10:
        max_hazards = 1
    elif depth < 20:
        max_hazards = 2
    else:
        max_hazards = 3

    chance = min(0.2 + (depth * 0.02), 0.85)

    if random.random() > chance or max_hazards == 0:
        return []

    amount = random.randint(1, max_hazards)
    return random.sample(hazard_names, amount)

def apply_hazard_modifiers(hazard_names):
    modifiers = {
        "time_modifier": 1.0,
        "mineral_modifier": 1.0,
        "danger_modifier": 0,
        "rare_loot_modifier": 1.0
    }

    for name in hazard_names:
        hazard = HAZARDS.get(name)
        if not hazard:
            continue
        
        effect = hazard["effect"]
        val = hazard["modifier"]

        if effect == "increase_layer_time":
            modifiers["time_modifier"] *= val
        elif effect == "reduce_mining_efficiency":
            modifiers["mineral_modifier"] *= val
        elif effect == "increase_difficulty":
            modifiers["danger_modifier"] += val
        elif effect == "reduce_rare_loot_chance":
            modifiers["rare_loot_modifier"] *= val

    return modifiers

def apply_rarity_modifier(base_rarity, modifier):
    return base_rarity * modifier
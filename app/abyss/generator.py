from app.abyss.biome_resolver import BiomeResolver
from app.data.minerals import MINERALS
from app.data.hazards import HAZARDS


class AbyssGenerator:
    def __init__(self, seed: int):
        self.biome_resolver = BiomeResolver(seed)

    def generate_layer(self, depth: int) -> dict:
        biome = self.biome_resolver.resolve(depth)

        minerals = [
            {
                "name": mineral,
                **MINERALS[mineral]
            }
            for mineral in biome.minerals
        ]

        hazards = [
            {
                "name": hazard,
                **HAZARDS[hazard]
            }
            for hazard in biome.hazards
        ]

        return {
            "depth": depth,
            "biome": biome.name,
            "base_difficulty": biome.difficulty,
            "minerals": minerals,
            "hazards": hazards
        }

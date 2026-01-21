import random
from app.data.biomes import BIOMES, BiomeData


class BiomeResolver:
    def __init__(self, seed: int):
        self.random = random.Random(seed)

    def resolve(self, depth: int) -> BiomeData:
        biome_size = 100
        transition_zone = 20

        index = depth // biome_size

        if index >= len(BIOMES) - 1:
            return BIOMES[-1]

        current_biome = BIOMES[index]
        next_biome = BIOMES[index + 1]

        depth_in_biome = depth % biome_size

        if depth_in_biome >= biome_size - transition_zone:
            transition_chance = (
                depth_in_biome - (biome_size - transition_zone)
            ) / transition_zone

            if self.random.random() < transition_chance:
                return next_biome

        return current_biome

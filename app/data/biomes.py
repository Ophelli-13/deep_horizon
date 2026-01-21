from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class BiomeData:
    name: str
    difficulty: int
    minerals: List[str]
    hazards: List[str]


BIOMES = [
    BiomeData(
        name="Cavernas Rasas",
        difficulty=1,
        minerals=["Cobre", "Carvão"],
        hazards=["Deslizamentos"]
    ),
    BiomeData(
        name="Fendas Rochosas",
        difficulty=2,
        minerals=["Ferro", "Quartzo"],
        hazards=["Gases Tóxicos"]
    ),
    BiomeData(
        name="Abismo Cristalino",
        difficulty=3,
        minerals=["Cristal Azul", "Prata"],
        hazards=["Explosões Arcanas"]
    ),
    BiomeData(
        name="Região Abissal",
        difficulty=4,
        minerals=["Ônix", "Ouro Negro"],
        hazards=["Entidades Sombras"]
    ),
]

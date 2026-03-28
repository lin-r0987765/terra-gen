"""生態區分類系統。"""

from __future__ import annotations

from enum import Enum
from typing import List


class Biome(Enum):
    """地形生態區類型。"""

    DEEP_OCEAN = "deep_ocean"
    OCEAN = "ocean"
    BEACH = "beach"
    GRASSLAND = "grassland"
    FOREST = "forest"
    DENSE_FOREST = "dense_forest"
    MOUNTAIN = "mountain"
    SNOW_PEAK = "snow_peak"
    DESERT = "desert"
    RIVER = "river"
    TOWN = "town"

    @property
    def display_name(self) -> str:
        """繁體中文名稱。"""
        names = {
            Biome.DEEP_OCEAN: "深海",
            Biome.OCEAN: "海洋",
            Biome.BEACH: "沙灘",
            Biome.GRASSLAND: "草原",
            Biome.FOREST: "森林",
            Biome.DENSE_FOREST: "密林",
            Biome.MOUNTAIN: "山脈",
            Biome.SNOW_PEAK: "雪峰",
            Biome.DESERT: "沙漠",
            Biome.RIVER: "河流",
            Biome.TOWN: "聚落",
        }
        return names.get(self, self.value)


class BiomeClassifier:
    """根據海拔與濕度判定生態區。"""

    def __init__(self, sea_level: float = 0.35) -> None:
        self.sea_level = sea_level

    def classify(self, elevation: float, moisture: float) -> Biome:
        """根據海拔和濕度分類生態區。

        Args:
            elevation: 海拔值 [0, 1]
            moisture: 濕度值 [0, 1]

        Returns:
            對應的 Biome 枚舉值
        """
        sl = self.sea_level

        # 水域
        if elevation < sl * 0.6:
            return Biome.DEEP_OCEAN
        if elevation < sl:
            return Biome.OCEAN
        if elevation < sl + 0.03:
            return Biome.BEACH

        # 陸地
        land_height = (elevation - sl) / (1.0 - sl)  # 正規化陸地高度

        if land_height > 0.85:
            return Biome.SNOW_PEAK
        if land_height > 0.6:
            return Biome.MOUNTAIN

        # 中低海拔根據濕度分類
        if moisture < 0.3:
            return Biome.DESERT if land_height < 0.3 else Biome.GRASSLAND
        if moisture > 0.6:
            return Biome.DENSE_FOREST
        if moisture > 0.4:
            return Biome.FOREST

        return Biome.GRASSLAND

    def classify_map(
        self,
        heightmap: List[List[float]],
        moisture_map: List[List[float]],
    ) -> List[List[Biome]]:
        """將整張地圖分類為生態區。"""
        height = len(heightmap)
        width = len(heightmap[0]) if height > 0 else 0
        biome_map: List[List[Biome]] = []

        for y in range(height):
            row: List[Biome] = []
            for x in range(width):
                biome = self.classify(heightmap[y][x], moisture_map[y][x])
                row.append(biome)
            biome_map.append(row)

        return biome_map

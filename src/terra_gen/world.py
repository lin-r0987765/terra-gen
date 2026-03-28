"""世界生成核心模組。"""

from __future__ import annotations

from typing import List, Optional, Set, Tuple

from .biome import Biome, BiomeClassifier
from .config import WorldConfig
from .noise import generate_heightmap, generate_moisture_map
from .renderer import Renderer, RenderStyle
from .river import generate_rivers
from .settlement import place_settlements


class World:
    """已生成的世界資料。"""

    def __init__(
        self,
        heightmap: List[List[float]],
        moisture_map: List[List[float]],
        biome_map: List[List[Biome]],
        river_cells: Set[Tuple[int, int]],
        towns: List[Tuple[int, int]],
        config: WorldConfig,
    ) -> None:
        self.heightmap = heightmap
        self.moisture_map = moisture_map
        self.biome_map = biome_map
        self.river_cells = river_cells
        self.towns = towns
        self.config = config
        self.width = config.width
        self.height = config.height

    def render(
        self,
        style: RenderStyle = RenderStyle.EMOJI,
        color: bool = True,
    ) -> str:
        """渲染世界地圖。"""
        renderer = Renderer(style=style, color=color)
        return renderer.render(self.biome_map, self.heightmap)

    def get_biome_at(self, x: int, y: int) -> Optional[Biome]:
        """取得指定座標的生態區。"""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.biome_map[y][x]
        return None

    def get_elevation_at(self, x: int, y: int) -> Optional[float]:
        """取得指定座標的海拔。"""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.heightmap[y][x]
        return None

    def stats(self) -> dict:
        """計算世界統計資料。"""
        from collections import Counter

        counter: Counter[Biome] = Counter()
        for row in self.biome_map:
            counter.update(row)

        total = self.width * self.height
        return {
            "尺寸": f"{self.width}x{self.height}",
            "種子": self.config.seed,
            "海平面": self.config.sea_level,
            "河流數": len(self.river_cells),
            "聚落數": len(self.towns),
            "生態區分布": {
                biome.display_name: f"{count / total * 100:.1f}%"
                for biome, count in counter.most_common()
            },
        }


class WorldGenerator:
    """世界生成器。"""

    def __init__(
        self,
        width: int = 80,
        height: int = 40,
        seed: int = 0,
    ) -> None:
        self.config = WorldConfig(width=width, height=height, seed=seed)

    @classmethod
    def from_config(cls, config: WorldConfig) -> "WorldGenerator":
        """從 WorldConfig 建立生成器。"""
        gen = cls.__new__(cls)
        gen.config = config
        return gen

    def generate(
        self,
        sea_level: Optional[float] = None,
        num_rivers: Optional[int] = None,
        num_towns: Optional[int] = None,
    ) -> World:
        """生成一個完整的世界。

        Args:
            sea_level: 覆蓋設定中的海平面
            num_rivers: 覆蓋設定中的河流數量
            num_towns: 覆蓋設定中的聚落數量

        Returns:
            生成的 World 物件
        """
        cfg = self.config
        if sea_level is not None:
            cfg.sea_level = sea_level
        if num_rivers is not None:
            cfg.num_rivers = num_rivers
        if num_towns is not None:
            cfg.num_towns = num_towns

        cfg.validate()

        # 1. 生成高度圖
        heightmap = generate_heightmap(
            cfg.width,
            cfg.height,
            seed=cfg.seed,
            scale=cfg.noise_scale,
            octaves=cfg.octaves,
            persistence=cfg.persistence,
            lacunarity=cfg.lacunarity,
        )

        # 2. 生成濕度圖
        moisture_map = generate_moisture_map(
            cfg.width,
            cfg.height,
            seed=cfg.seed,
            scale=cfg.moisture_scale,
            octaves=cfg.moisture_octaves,
        )

        # 3. 分類生態區
        classifier = BiomeClassifier(sea_level=cfg.sea_level)
        biome_map = classifier.classify_map(heightmap, moisture_map)

        # 4. 生成河流
        river_cells: Set[Tuple[int, int]] = set()
        if cfg.num_rivers > 0:
            river_cells = generate_rivers(
                heightmap,
                biome_map,
                num_rivers=cfg.num_rivers,
                min_length=cfg.river_min_length,
                seed=cfg.seed,
            )
            # 在生態區圖上標記河流
            for rx, ry in river_cells:
                if biome_map[ry][rx] not in (Biome.OCEAN, Biome.DEEP_OCEAN):
                    biome_map[ry][rx] = Biome.RIVER

        # 5. 放置聚落
        towns: List[Tuple[int, int]] = []
        if cfg.num_towns > 0:
            towns = place_settlements(
                heightmap,
                biome_map,
                river_cells,
                num_towns=cfg.num_towns,
                min_distance=cfg.town_min_distance,
                seed=cfg.seed,
            )
            for tx, ty in towns:
                biome_map[ty][tx] = Biome.TOWN

        return World(
            heightmap=heightmap,
            moisture_map=moisture_map,
            biome_map=biome_map,
            river_cells=river_cells,
            towns=towns,
            config=cfg,
        )

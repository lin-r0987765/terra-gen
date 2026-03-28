"""聚落放置演算法 — 智能決定城鎮位置。"""

from __future__ import annotations

import math
import random
from typing import List, Set, Tuple

from .biome import Biome


def _distance(a: Tuple[int, int], b: Tuple[int, int]) -> float:
    """計算兩點之間的歐幾里得距離。"""
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)


def _score_location(
    x: int,
    y: int,
    heightmap: List[List[float]],
    biome_map: List[List[Biome]],
    river_cells: Set[Tuple[int, int]],
    width: int,
    height: int,
) -> float:
    """評估某位置作為聚落的適合度分數。

    考慮因素：
    - 地形平坦度（周圍高度差越小越好）
    - 靠近水源（河流或海岸）
    - 不能在水中或山頂
    """
    biome = biome_map[y][x]

    # 排除不適合的地形
    if biome in (Biome.DEEP_OCEAN, Biome.OCEAN, Biome.SNOW_PEAK, Biome.MOUNTAIN):
        return -1.0

    score = 0.0

    # 平坦度分數（周圍 3x3 區域的高度標準差）
    neighbors: List[float] = []
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height:
                neighbors.append(heightmap[ny][nx])

    if neighbors:
        mean = sum(neighbors) / len(neighbors)
        variance = sum((h - mean) ** 2 for h in neighbors) / len(neighbors)
        flatness = 1.0 - min(1.0, math.sqrt(variance) * 10)
        score += flatness * 3.0

    # 靠近水源的分數
    min_water_dist = float("inf")
    search_radius = 15
    for dy in range(-search_radius, search_radius + 1):
        for dx in range(-search_radius, search_radius + 1):
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height:
                is_water = (
                    biome_map[ny][nx] in (Biome.OCEAN, Biome.DEEP_OCEAN)
                    or (nx, ny) in river_cells
                )
                if is_water:
                    d = _distance((x, y), (nx, ny))
                    min_water_dist = min(min_water_dist, d)

    if min_water_dist < float("inf"):
        water_score = max(0.0, 1.0 - min_water_dist / search_radius)
        score += water_score * 2.0

    # 草原和森林邊緣有加分
    if biome == Biome.GRASSLAND:
        score += 1.0
    elif biome == Biome.FOREST:
        score += 0.5

    return score


def place_settlements(
    heightmap: List[List[float]],
    biome_map: List[List[Biome]],
    river_cells: Set[Tuple[int, int]],
    num_towns: int = 3,
    min_distance: int = 10,
    seed: int = 0,
) -> List[Tuple[int, int]]:
    """在地圖上放置聚落。

    Args:
        heightmap: 高度圖
        biome_map: 生態區圖
        river_cells: 河流格子座標
        num_towns: 聚落數量
        min_distance: 聚落之間的最小距離
        seed: 隨機種子

    Returns:
        聚落座標列表
    """
    rng = random.Random(seed + 7777)
    map_height = len(heightmap)
    map_width = len(heightmap[0]) if map_height > 0 else 0

    if map_width == 0 or map_height == 0:
        return []

    # 對所有位置評分（抽樣以提高效率）
    sample_size = min(map_width * map_height, 2000)
    all_positions = [
        (x, y) for y in range(map_height) for x in range(map_width)
    ]
    rng.shuffle(all_positions)
    sampled = all_positions[:sample_size]

    scored: List[Tuple[float, int, int]] = []
    for x, y in sampled:
        s = _score_location(x, y, heightmap, biome_map, river_cells, map_width, map_height)
        if s > 0:
            scored.append((s, x, y))

    scored.sort(reverse=True)

    towns: List[Tuple[int, int]] = []
    for _score, x, y in scored:
        if len(towns) >= num_towns:
            break
        # 確保與現有聚落保持距離
        too_close = any(_distance((x, y), t) < min_distance for t in towns)
        if not too_close:
            towns.append((x, y))

    return towns

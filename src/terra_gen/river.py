"""河流生成模組 — 從高處向低處模擬水流路徑。"""

from __future__ import annotations

import random
from typing import List, Set, Tuple

from .biome import Biome


def generate_rivers(
    heightmap: List[List[float]],
    biome_map: List[List[Biome]],
    num_rivers: int = 3,
    min_length: int = 10,
    seed: int = 0,
) -> Set[Tuple[int, int]]:
    """在地形上生成河流。

    演算法：
    1. 從高海拔處隨機選取起始點
    2. 每一步向周圍最低的鄰居移動
    3. 到達海洋或無法前進時停止

    Args:
        heightmap: 高度圖
        biome_map: 生態區圖
        num_rivers: 河流數量
        min_length: 最短河流長度（太短的會被捨棄）
        seed: 隨機種子

    Returns:
        河流格子座標的集合
    """
    rng = random.Random(seed + 9999)
    height = len(heightmap)
    width = len(heightmap[0]) if height > 0 else 0

    if width == 0 or height == 0:
        return set()

    # 收集高海拔陸地點作為候選起點
    candidates: List[Tuple[int, int]] = []
    for y in range(height):
        for x in range(width):
            land_biome = biome_map[y][x]
            if land_biome in (Biome.MOUNTAIN, Biome.SNOW_PEAK):
                candidates.append((x, y))

    if not candidates:
        return set()

    rng.shuffle(candidates)
    river_cells: Set[Tuple[int, int]] = set()
    rivers_created = 0

    directions = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]

    for start_x, start_y in candidates:
        if rivers_created >= num_rivers:
            break

        path: List[Tuple[int, int]] = []
        visited: Set[Tuple[int, int]] = set()
        cx, cy = start_x, start_y

        while True:
            if (cx, cy) in visited:
                break
            visited.add((cx, cy))
            path.append((cx, cy))

            # 到達水域就停止
            if biome_map[cy][cx] in (Biome.OCEAN, Biome.DEEP_OCEAN):
                break

            # 找最低的鄰居
            best_x, best_y = cx, cy
            best_h = heightmap[cy][cx]

            for dx, dy in directions:
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < width and 0 <= ny < height:
                    if heightmap[ny][nx] < best_h and (nx, ny) not in visited:
                        best_h = heightmap[ny][nx]
                        best_x, best_y = nx, ny

            # 無法前進
            if (best_x, best_y) == (cx, cy):
                break

            cx, cy = best_x, best_y

        if len(path) >= min_length:
            river_cells.update(path)
            rivers_created += 1

    return river_cells

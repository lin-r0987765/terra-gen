"""Perlin 噪聲實作 — 純 Python，無外部依賴。"""

from __future__ import annotations

import math
import random
from typing import List


class PerlinNoise:
    """2D Perlin 噪聲生成器。

    使用經典的 Ken Perlin 改進版演算法，
    透過排列表（permutation table）與梯度向量產生連續隨機噪聲。
    """

    def __init__(self, seed: int = 0) -> None:
        self.seed = seed
        self._perm = self._build_permutation_table(seed)

    @staticmethod
    def _build_permutation_table(seed: int) -> List[int]:
        """建立 512 長度的排列表。"""
        rng = random.Random(seed)
        p = list(range(256))
        rng.shuffle(p)
        return p + p  # 重複一次以避免索引溢位

    @staticmethod
    def _fade(t: float) -> float:
        """平滑插值函數 6t^5 - 15t^4 + 10t^3。"""
        return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)

    @staticmethod
    def _lerp(a: float, b: float, t: float) -> float:
        """線性插值。"""
        return a + t * (b - a)

    def _grad(self, hash_val: int, x: float, y: float) -> float:
        """計算梯度點積。"""
        h = hash_val & 3
        if h == 0:
            return x + y
        elif h == 1:
            return -x + y
        elif h == 2:
            return x - y
        else:
            return -x - y

    def noise2d(self, x: float, y: float) -> float:
        """計算 2D Perlin 噪聲值，回傳範圍約 [-1, 1]。"""
        p = self._perm

        xi = int(math.floor(x)) & 255
        yi = int(math.floor(y)) & 255

        xf = x - math.floor(x)
        yf = y - math.floor(y)

        u = self._fade(xf)
        v = self._fade(yf)

        aa = p[p[xi] + yi]
        ab = p[p[xi] + yi + 1]
        ba = p[p[xi + 1] + yi]
        bb = p[p[xi + 1] + yi + 1]

        x1 = self._lerp(self._grad(aa, xf, yf), self._grad(ba, xf - 1, yf), u)
        x2 = self._lerp(
            self._grad(ab, xf, yf - 1), self._grad(bb, xf - 1, yf - 1), u
        )

        return self._lerp(x1, x2, v)

    def fractal(
        self,
        x: float,
        y: float,
        octaves: int = 6,
        persistence: float = 0.5,
        lacunarity: float = 2.0,
    ) -> float:
        """分形布朗運動（fBm）— 多層噪聲疊加。

        Args:
            x, y: 座標
            octaves: 噪聲層數
            persistence: 每層振幅衰減因子
            lacunarity: 每層頻率增加因子

        Returns:
            疊加後的噪聲值，範圍約 [-1, 1]
        """
        total = 0.0
        amplitude = 1.0
        frequency = 1.0
        max_value = 0.0

        for _ in range(octaves):
            total += self.noise2d(x * frequency, y * frequency) * amplitude
            max_value += amplitude
            amplitude *= persistence
            frequency *= lacunarity

        return total / max_value if max_value != 0 else 0.0


def generate_heightmap(
    width: int,
    height: int,
    seed: int = 0,
    scale: float = 0.03,
    octaves: int = 6,
    persistence: float = 0.5,
    lacunarity: float = 2.0,
) -> List[List[float]]:
    """生成 2D 高度圖。

    Returns:
        2D 陣列，值範圍 [0, 1]
    """
    noise = PerlinNoise(seed)
    heightmap: List[List[float]] = []

    for y in range(height):
        row: List[float] = []
        for x in range(width):
            val = noise.fractal(
                x * scale,
                y * scale,
                octaves=octaves,
                persistence=persistence,
                lacunarity=lacunarity,
            )
            # 正規化到 [0, 1]
            normalized = (val + 1.0) / 2.0
            row.append(max(0.0, min(1.0, normalized)))
        heightmap.append(row)

    return heightmap


def generate_moisture_map(
    width: int,
    height: int,
    seed: int = 0,
    scale: float = 0.025,
    octaves: int = 4,
) -> List[List[float]]:
    """生成 2D 濕度圖（使用不同種子偏移）。"""
    return generate_heightmap(
        width, height, seed=seed + 31337, scale=scale, octaves=octaves
    )
